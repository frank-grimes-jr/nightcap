"""Transfer immutable AA release inputs to the archive and run its coordinator."""
import argparse
import gzip
import hashlib
import json
import shlex
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAGE = '/mnt/archive/nightcap-releases/thj-aa-20261205-v1'
SSH = ['C:/Windows/System32/OpenSSH/ssh.exe', '-i', 'C:/Users/verre/.ssh/nightcap_ovh',
       '-o', 'BatchMode=yes', '-o', 'StrictHostKeyChecking=yes', '-o', 'ConnectTimeout=15',
       'ubuntu@135.148.47.202']
INSTALL = """import gzip,hashlib,os,sys,tempfile,shutil
from pathlib import Path
stage,relative,pin,size=sys.argv[1:]
stage=Path(stage); target=stage/relative; archive=Path('/mnt/archive')
assert archive.is_mount() and archive.stat().st_dev!=Path('/opt/nightcap').stat().st_dev
assert stage.parent==archive/'nightcap-releases' and target.resolve().is_relative_to(stage)
assert stage.resolve()==stage
os.umask(0o077);target.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
assert target.parent.stat().st_dev==archive.stat().st_dev
with tempfile.NamedTemporaryFile(dir=target.parent) as f:
 with gzip.GzipFile(fileobj=sys.stdin.buffer) as src:shutil.copyfileobj(src,f,1024*1024)
 f.flush();os.fsync(f.fileno());assert f.tell()==int(size);f.seek(0)
 assert hashlib.file_digest(f,'sha256').hexdigest()==pin
 if target.exists():
  with target.open('rb') as prev:assert hashlib.file_digest(prev,'sha256').hexdigest()==pin
 else:os.link(f.name,target)
print(relative,pin,flush=True)
"""

def send(file, name, pin=None):
    with file.open('rb') as src:
        actual = hashlib.file_digest(src, 'sha256').hexdigest()
        assert pin is None or pin == actual
        src.seek(0)
        with tempfile.TemporaryFile() as payload:
            with gzip.GzipFile(fileobj=payload,mode='wb',compresslevel=3) as dst:
                shutil.copyfileobj(src,dst,1024*1024)
            payload.seek(0)
            subprocess.run([*SSH,shlex.join(['sudo','-n','python3','-c',INSTALL,STAGE,name,actual,str(file.stat().st_size)])],
                           stdin=payload,check=True,timeout=1200)

def action(verb):
    import sys
    code = """import json,sys,subprocess
from pathlib import Path
stage=Path(sys.argv[1]);verb=sys.argv[2];unit='nightcap-thj-aa-20261205-'+verb
if verb=='status':
 for action in ('prepare','prepare-v2','activate-v2','verify-v2'):
  log=stage/(action+'.log')
  if log.exists():
   print(action,subprocess.run(['systemctl','show','nightcap-thj-aa-20261205-'+action,'-p','ActiveState,Result,ExecMainStatus'],capture_output=True,text=True).stdout,log.read_text()[-2200:])
 print(sorted(p.name for p in stage.glob('*.json')))
elif verb=='receipt':
 print((stage/'deployed.json').read_text())
else:
 assert verb in ('prepare','activate','verify')
 unit+='-v2'
 log=stage/(verb+'-v2.log')
 with log.open('x'):pass
 subprocess.run(['systemd-run','--unit='+unit,'--setenv=PYTHONOPTIMIZE=0','--property=WorkingDirectory='+str(stage),'--property=StandardOutput=append:'+str(log),'--property=StandardError=append:'+str(log),'python3','-E','-B',str(stage/'coordinator-v2.py'),verb],check=True)
"""
    subprocess.run([*SSH,shlex.join(['sudo','-n','python3','-c',code,STAGE,verb])],check=True)

if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['native','send','prepare','activate','verify','status','receipt'])
    p.add_argument('path',nargs='?',type=Path);p.add_argument('name',nargs='?');a=p.parse_args()
    if a.action=='native':
        receipt=json.loads((HERE.parent/'native-build.json').read_bytes())
        for name,pin in receipt['targets'].items():send(a.path/name,'bin/'+name,pin)
    elif a.action=='send':send(a.path,a.name)
    else:action(a.action)
