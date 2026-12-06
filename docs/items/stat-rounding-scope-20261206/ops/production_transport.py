"""Authenticated archive transport and one-shot correction jobs; never replay jobs."""
import argparse
import gzip
import hashlib
import json
import re
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'docs/releases/thj-aa-completion/ops'))
from transport import SSH
REMOTE='/mnt/archive/item-stat-rounding-scope-20261206/release-production-v1'
UNIT='nightcap-rounding-scope-20261206-v1-'

def configure(stage):
    global REMOTE,UNIT
    match=re.fullmatch(r'release-production-v([1-9][0-9]*)',stage.name)
    assert match and stage.resolve().parent==ROOT/'artifacts/item-stat-rounding-scope-20261206'
    REMOTE='/mnt/archive/item-stat-rounding-scope-20261206/'+stage.name
    UNIT='nightcap-rounding-scope-20261206-v'+match[1]+'-'

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def remote(code,timeout=120):
    r=subprocess.run([*SSH,'sudo -n python3 -B -'],input=code.encode(),capture_output=True,timeout=timeout)
    if r.returncode:raise RuntimeError(r.stderr.decode(errors='replace')[-2500:])
    return json.loads(r.stdout)

def upload(stage):
    manifest=json.loads((stage/'manifest.json').read_bytes())
    for name,pin in {**manifest['files'],'manifest.json':sha(stage/'manifest.json')}.items():
        path=stage/name;assert Path(name).name==name and sha(path)==pin
        code=f'''import gzip,hashlib,os,shutil,sys,tempfile
from pathlib import Path
stage=Path({REMOTE!r});archive=Path('/mnt/archive');target=stage/{name!r}
assert archive.is_mount() and archive.stat().st_dev!=Path('/opt/nightcap').stat().st_dev
assert stage.resolve()==stage and target.parent==stage
os.umask(0o077);stage.mkdir(parents=True,exist_ok=True)
assert stage.stat().st_dev==archive.stat().st_dev
assert not any((stage/n).exists() for n in ('preparation-started.json','prepared.json','prepare-request.json'))
with tempfile.NamedTemporaryFile(dir=stage) as f:
 with gzip.GzipFile(fileobj=sys.stdin.buffer) as src:shutil.copyfileobj(src,f,1024*1024)
 f.flush();os.fsync(f.fileno());assert f.tell()=={path.stat().st_size};f.seek(0)
 assert hashlib.file_digest(f,'sha256').hexdigest()=={pin!r}
 if target.exists():
  assert not target.is_symlink()
  with target.open('rb') as old:assert hashlib.file_digest(old,'sha256').hexdigest()=={pin!r}
 else:os.link(f.name,target)
print('verified')
'''
        with tempfile.TemporaryFile() as payload:
            with gzip.GzipFile(fileobj=payload,mode='wb',compresslevel=3) as out:
                with path.open('rb') as source:
                    import shutil
                    shutil.copyfileobj(source,out,1024*1024)
            payload.seek(0)
            r=subprocess.run([*SSH,'sudo -n python3 -B -c '+shlex.quote(code)],stdin=payload,capture_output=True,timeout=1200)
            if r.returncode:raise RuntimeError(r.stderr.decode(errors='replace')[-1500:])
        print(json.dumps(dict(uploaded=name,sha256=pin)),flush=True)

def start(stage,action):
    assert action in ('prepare','activate','verify')
    m=json.loads((stage/'manifest.json').read_bytes());pin=sha(stage/'manifest.json')
    args=['python3','-B',REMOTE+'/production_release.py',action,'--stage',REMOTE,'--manifest-sha256',pin]
    if action!='prepare':
        prepared=json.loads((stage/'prepared.json').read_bytes())
        assert prepared['status']=='PASS' and prepared['manifest']==pin
        args+=['--prepared-sha256',sha(stage/'prepared.json')]
    main=None
    if action=='activate':
        main=subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip()
        subprocess.run(['git','merge-base','--is-ancestor',m['source'],main],cwd=ROOT,check=True)
        for name,entry in m['reviewed_sources'].items():
            raw=subprocess.check_output(['git','show',main+':'+entry['path']],cwd=ROOT)
            assert hashlib.sha256(raw).hexdigest()==entry['git_blob_sha256']
        local=json.loads((ROOT/'docs/items/stat-rounding-scope-20261206/local-verified.json').read_bytes())
        assert local['status']=='PASS'
    code=f'''import hashlib,json,subprocess,os
from pathlib import Path
p=Path({REMOTE!r});unit={UNIT+action!r};pin={pin!r}
assert hashlib.sha256((p/'manifest.json').read_bytes()).hexdigest()==pin
m=json.loads((p/'manifest.json').read_bytes())
for name,digest in m['files'].items():
 f=p/name;assert f.is_file() and not f.is_symlink() and hashlib.sha256(f.read_bytes()).hexdigest()==digest
request=p/{action+'-request.json'!r};assert not request.exists(),'Existing intent: inspect status, never replay'
assert subprocess.check_output(['systemctl','show',unit,'--property=LoadState','--value'],text=True).strip()=='not-found'
with request.open('x') as f:json.dump(dict(action={action!r},manifest=pin,main={main!r},source=m['source']),f);f.flush();os.fsync(f.fileno())
subprocess.run(['systemd-run','--unit='+unit,'--collect','--property=WorkingDirectory='+str(p),'--property=StandardOutput=append:'+str(p/{action+'.log'!r}),'--property=StandardError=append:'+str(p/{action+'.log'!r}),*{args!r}],check=True,stdout=subprocess.DEVNULL)
print(json.dumps(dict(status='STARTED',action={action!r},unit=unit)))
'''
    return remote(code)

def status(action):
    return remote(f'''import json,subprocess
from pathlib import Path
p=Path({REMOTE!r});state=subprocess.check_output(['systemctl','show',{UNIT+action!r},'--property=ActiveState,SubState,Result,ExecMainStatus,LoadState'],text=True).splitlines()
names=[f.name for f in p.glob('*.json') if f.name.endswith(('started.json','prepared.json','deployed.json','held.json','verified.json','closed.json','applied.json','image-built.json','rehearsal-public-float.json','rehearsal.json','drained.json','stopped.json','backup.json','opening.json','startup-ready.json'))]
out=dict(unit=state,receipts=sorted(names))
if 'ActiveState=active' not in state and (p/{action+'.log'!r}).exists():out['log_tail']=(p/{action+'.log'!r}).read_text(errors='replace')[-1800:]
print(json.dumps(out))
''')

def collect(stage):
    value=remote(f'''import json,base64,hashlib
from pathlib import Path
p=Path({REMOTE!r});names=['prepared.json','install-envelope.json','deployed.json','independent-verified.json','backup.json','verified-closed.json','opening.json','held.json','recovery-started.json','recovery-verified-closed.json','startup-ready.json','rehearsal.json']
print(json.dumps({{n:base64.b64encode((p/n).read_bytes()).decode() for n in names if (p/n).exists()}}))
''')
    import base64
    for name,encoded in value.items():
        raw=base64.b64decode(encoded,validate=True);target=stage/name
        if target.exists():assert target.read_bytes()==raw
        else:target.write_bytes(raw)
    return dict(collected=sorted(value))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=('upload','start','status','collect'))
    p.add_argument('--stage',type=Path,required=True);p.add_argument('--action',choices=('prepare','activate','verify'))
    a=p.parse_args()
    configure(a.stage)
    if a.command=='upload':upload(a.stage)
    else:print(json.dumps(start(a.stage,a.action) if a.command=='start' else status(a.action) if a.command=='status' else collect(a.stage)))
