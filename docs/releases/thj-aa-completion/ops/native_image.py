"""Build and exercise the candidate against the actual production base layers."""
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

BASE = 'sha256:906dbf290c41d3b333dac82680ea1127728cf725f9ac50ec97a4e9fe8d119460'
STAGE = Path(__file__).resolve().parent
ROOT = Path('/opt/nightcap/deploy/production')
BINS = {'zone':'1e116cbbc9bde7ac1ba580d737704d078cd6e89b130f9fbff479e1fcd026feef',
        'world':'7d064f3437c8198722c537a089a9df183bd877a25852c18bc3baf5ac99e51925',
        'shared_memory':'255d385170a6c13f6f646c680e4993e653cec3db12f348a505d153b60cca5e9c'}
def sha(file):
    with file.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

def image():
    current=subprocess.check_output(['docker','inspect','--format','{{.Image}}','nightcap-production-game-1'],text=True).strip()
    assert current==BASE and all(sha(STAGE/'bin'/k)==v for k,v in BINS.items())
    assert shutil.disk_usage(ROOT).free>1600*1024**2
    tag='nightcap-game:'+STAGE.name
    subprocess.run(['docker','tag',BASE,tag+'-base'],check=True)
    # Only binary inputs enter the Docker build context.
    layer='FROM '+tag+'-base\nCOPY --chmod=0755 world zone shared_memory /opt/nightcap/bin/\n'
    subprocess.run(['docker','build','--network','none','--pull=false','-f','-','-t',tag,str(STAGE/'bin')],input=layer,text=True,check=True)
    target=subprocess.check_output(['docker','image','inspect','--format','{{.Id}}',tag],text=True).strip()
    for name in BINS:
        command=['docker','run','--rm','--network','none','--entrypoint','ldd',target,'-r','/opt/nightcap/bin/'+name]
        log=subprocess.check_output(command,text=True,stderr=subprocess.STDOUT)
        assert 'not found' not in log and 'undefined symbol' not in log, name+' '+log
    init="import sys;sys.path.insert(0,'/opt/nightcap');import start;start.validate_native()"
    subprocess.run(['docker','run','--rm','--network','none','--entrypoint','python3',target,'-c',init],check=True)
    subprocess.run(['docker','run','--rm','--network','none','--entrypoint','/opt/nightcap/bin/loginserver',target,'--nightcap-crypto-self-test'],check=True)
    return target

if __name__=='__main__':
    os.umask(0o077)
    result={'base':BASE,'target':image(),'binaries':BINS}
    with (STAGE/'image.json').open('x') as f:json.dump(result,f)
    print(json.dumps(result),flush=True)

