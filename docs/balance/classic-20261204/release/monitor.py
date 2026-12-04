"""Strict upload and preflight-only monitoring. No activation action exists."""
import argparse,hashlib,json,shlex,subprocess,tarfile,tempfile
from pathlib import Path
from control import SSH
HERE=Path(__file__).resolve().parent
REMOTE='/opt/nightcap/releases/classic-balance-20261204-v2'
UNIT='nightcap-classic-balance-20261204-v2-preflight'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def remote(code):
    r=subprocess.run([*SSH,'sudo -n python3 -'],input=code,text=True,capture_output=True,timeout=120)
    if r.returncode:raise RuntimeError(r.stderr[-2000:])
    return json.loads(r.stdout)
def upload(stage):
    manifest=json.loads((stage/'manifest.json').read_bytes());files=dict(manifest['files'],**{'manifest.json':sha(stage/'manifest.json')})
    assert set(files)=={'manifest.json','release.py','content.py','isolated.py','build.json','bin/zone','runtime-contract.json','item-policy.json','migration.json','forward.sql','rollback.sql'}
    for name,pin in files.items():assert sha(stage/name)==pin and not (stage/name).is_symlink()
    installer="""import hashlib,io,json,os,sys,tarfile
from pathlib import Path
os.umask(0o077);root=Path('/opt/nightcap/releases');folder=Path(destination)
assert folder.parent==root and not folder.exists() and not folder.is_symlink()
folder.mkdir(mode=0o700);seen=set()
with tarfile.open(fileobj=sys.stdin.buffer,mode='r|gz') as archive:
 for member in archive:
  assert member.name in files and member.name not in seen and member.isfile() and not member.issym() and 0<member.size<300000000
  target=folder/member.name;assert target.resolve().is_relative_to(folder)
  raw=archive.extractfile(member).read();assert len(raw)==member.size and hashlib.sha256(raw).hexdigest()==files[member.name]
  target.parent.mkdir(mode=0o700,exist_ok=True)
  with target.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
  target.chmod(0o700 if member.name=='bin/zone' else 0o600);seen.add(member.name)
assert seen==set(files)
print(json.dumps({'stage':str(folder),'manifest':files['manifest.json'],'files':len(files)}))
"""
    code=f'destination={REMOTE!r}\nfiles={files!r}\n'+installer
    with tempfile.TemporaryFile() as bundle:
        with tarfile.open(fileobj=bundle,mode='w:gz',compresslevel=2) as archive:
            for name in sorted(files):archive.add(stage/name,arcname=name,recursive=False)
        bundle.seek(0)
        r=subprocess.run([*SSH,shlex.join(['sudo','-n','python3','-c',code])],stdin=bundle,capture_output=True,text=True,timeout=300)
    if r.returncode:raise RuntimeError(r.stderr[-2000:])
    result=json.loads(r.stdout);(HERE/'staged-v2.json').write_text(json.dumps(result,indent=2)+'\n');return result

def preflight():
    code=f'''import json,subprocess
from pathlib import Path
folder=Path({REMOTE!r});log=folder/'preflight.log'
assert not log.exists() and not (folder/'preflight.json').exists() and not (folder/'evidence/activation').exists(),'Existing attempt: inspect; never replay'
with log.open('x'):pass
subprocess.run(['systemd-run','--unit={UNIT}','--property=WorkingDirectory='+str(folder),'--property=StandardOutput=append:'+str(log),'--property=StandardError=append:'+str(log),'/usr/bin/python3','-B',str(folder/'release.py'),'preflight'],check=True,capture_output=True)
print(json.dumps({{'unit':{UNIT!r},'started':True}}))
'''
    return remote(code)
def status():
    code=f'''import json,subprocess
from pathlib import Path
folder=Path({REMOTE!r});log=folder/'preflight.log';receipt=folder/'preflight.json'
state=subprocess.check_output(['systemctl','show',{UNIT!r},'--property=LoadState,ActiveState,Result,ExecMainStatus'],text=True)
data=json.loads(receipt.read_bytes()) if receipt.exists() else None
if data:data={{k:v for k,v in data.items() if k!='runtime_files'}}
print(json.dumps({{'unit':state.splitlines(),'receipt':data,'log_tail':log.read_text()[-2500:] if log.exists() else '', 'activation_exists':(folder/'evidence/activation').exists()}}))
'''
    result=remote(code);assert not result['activation_exists']
    (HERE/'preflight-status-v2.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['upload','preflight','status']);p.add_argument('--package',type=Path);a=p.parse_args()
    print(json.dumps(upload(a.package) if a.action=='upload' else preflight() if a.action=='preflight' else status(),indent=2))
