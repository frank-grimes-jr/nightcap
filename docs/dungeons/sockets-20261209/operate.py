"""Targeted rollout driver. Local stage pins precede every invocation."""
import hashlib,json,os,shlex,subprocess,sys,tarfile,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
ART=ROOT/'artifacts/sockets'
sys.path[:0]=[str(ROOT/'docs/dungeons/sockets-20261209'),str(ROOT/'docs/releases/thj-aa-completion/ops')]
from release import read,sha,save,authenticate
from transport import SSH
env,version,action=sys.argv[1:]
assert env in ('local','production') and version.isdigit()
name=f'dungeon-sockets-20261209-{env}-v{version}'
stage=ART/name
remote='/mnt/archive/nightcap-releases/'+name
pin=sha(stage/'manifest.json')
if env=='local':
    m=authenticate(stage,pin)
else:
    m=read(stage/'manifest.json')
    for key,digest in m['files'].items():
        assert Path(key).name==key and sha(stage/key)==digest,key
assert m['environment']==env
def ssh(code, *args, **kw):
    return subprocess.run([*SSH,shlex.join(['sudo','-n','python3','-B','-c',code,remote,pin,*args])],check=True,**kw)
head="""import sys,json,hashlib,os,subprocess
from pathlib import Path
p=Path(sys.argv[1]);pin=sys.argv[2]
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert p.parent==Path('/mnt/archive/nightcap-releases') and p.name.startswith('dungeon-sockets-20261209-production-v')
assert p.resolve()==p and Path('/mnt/archive').is_mount()
os.umask(0o077)
"""
check="""assert sha(p/'manifest.json')==pin
m=json.loads((p/'manifest.json').read_bytes())
assert m['environment']=='production' and m['kind']=='dungeon-sockets-20261209'
for filename,digest in m['helpers'].items():assert sha(Path(filename))==digest
"""
if action=='ship':
    assert env=='production' and m['archive']==remote+'-runtime'
    with tempfile.TemporaryFile() as payload:
        with tarfile.open(fileobj=payload,mode='w:gz',compresslevel=2) as stream:
            for key in ['manifest.json',*m['files']]:
                stream.add(stage/key,arcname=key,recursive=False)
        payload.seek(0)
        ssh(head+"""import tarfile,shutil
assert Path('/mnt/archive').stat().st_dev!=Path('/opt/nightcap').stat().st_dev
assert shutil.disk_usage('/mnt/archive').free>4550000000 and shutil.disk_usage('/opt/nightcap').free>2500000000
p.mkdir(mode=0o700)
with tarfile.open(fileobj=sys.stdin.buffer,mode='r|gz') as t:
 for entry in t:
  assert entry.isfile() and Path(entry.name).name==entry.name and entry.size<500000000
  with (p/entry.name).open('xb') as f:shutil.copyfileobj(t.extractfile(entry),f)
"""+check+"""assert set(q.name for q in p.iterdir())=={'manifest.json',*m['files']}
for key,digest in m['files'].items():assert sha(p/key)==digest,key
assert m['archive']==str(p)+'-runtime'
Path(m['archive']).mkdir(mode=0o700)
print('Verified production package',pin)
""",stdin=payload,timeout=1200)
elif action=='status':
    ssh(head+check+"""for name in ('prepare','activate','verify'):
 log=p/(name+'.log')
 if log.exists():print(name,log.read_text(errors='replace')[-1400:])
print([q.name for q in p.glob('*.json') if q.name not in m['files']])
""")
elif action in ('prepare','activate','verify'):
    args=[action,pin]
    data=b''
    if action!='prepare':
        if env=='local':
            args.append(sha(stage/'prepared.json'))
        else:
            args.append(ssh(head+check+"print(sha(p/'prepared.json'))",capture_output=True).stdout.decode().strip())
    if action=='activate':
        sys.path.insert(0,str(stage))
        from binary_release import ancestry
        auth=ancestry(ROOT,m['source'],env)
        if env=='production':
            local=ART/f'dungeon-sockets-20261209-local-v{version}'
            receipt=read(local/'independent-verified.json')
            assert receipt['manifest']==sha(local/'manifest.json') and receipt['prepared_sha256']==sha(local/'prepared.json')
            assert receipt['deployed_sha256']==sha(local/'deployed.json') and not (local/'held.json').exists()
            auth['local']=receipt
        save(stage,'approval.json',auth)
        data=(stage/'approval.json').read_bytes()
        args.append(sha(stage/'approval.json'))
    if env=='local':
        subprocess.run([sys.executable,'-B',stage/'release.py',*args],check=True,cwd=ROOT)
    else:
        ssh(head+check+"""args=sys.argv[3:]
action=args[0]
assert action in ('prepare','activate','verify')
assert sha(p/'release.py')==m['files']['release.py']
if action=='activate':
 data=sys.stdin.buffer.read()
 assert hashlib.sha256(data).hexdigest()==args[-1]
 with (p/'approval.json').open('xb') as f:f.write(data)
log=p/(action+'.log')
with log.open('x'):pass
subprocess.run(['systemd-run','--unit='+p.name+'-'+action,'--property=WorkingDirectory='+str(p),'--property=StandardOutput=append:'+str(log),'--property=StandardError=append:'+str(log),'python3','-E','-B',str(p/'release.py'),*args],check=True)
""",*args,input=data)
elif action=='receipt':
    value=json.loads(ssh(head+check+"print((p/'independent-verified.json').read_text())",capture_output=True).stdout)
    assert value['status']=='PASS' and value['manifest']==pin
    save(stage,'independent-verified.json',value)
else:raise ValueError(action)
