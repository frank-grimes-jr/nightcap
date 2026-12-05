"""Disposable /proc UID diagnostic; no game volumes, network, or service boot."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time
import uuid

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
IMAGE='sha256:1b7eb643fc8a02c180c0149e1dbc6b96b65e20a9f6dae10645d044f8c3172db2'


def run():
    source=(ROOT/'artifacts/stat-rounding-20261205/release-local-v3/world_start.py').read_text()
    token=uuid.uuid4().hex
    label='nightcap.rounding-world-probe='+token
    command=['docker','run','-d','--read-only','--network','none','--user','1000:1000','--label',label,
             '--entrypoint','python3',IMAGE,'-c',
             'import ctypes,time; assert ctypes.CDLL(None).prctl(15,b"world",0,0,0)==0; time.sleep(120)']
    cid=subprocess.check_output(command,text=True,timeout=30).strip()
    result={'image':IMAGE,'probe_sha256':hashlib.sha256(source.encode()).hexdigest()}
    try:
        inspected=json.loads(subprocess.check_output(['docker','inspect',cid],timeout=30))[0]
        assert inspected['Config']['Labels']['nightcap.rounding-world-probe']==token
        assert inspected['Config']['User']=='1000:1000' and inspected['HostConfig']['ReadonlyRootfs']
        assert inspected['HostConfig']['NetworkMode']=='none' and not inspected['Mounts']
        result['isolated']=True
        probe=source+'\nprint(json.dumps(capture(executable=Path(__import__("sys").executable).resolve())))\n'
        # Disable only the CLI's default WORLD argument; the actual capture body
        # and all roster/identity/hash checks run verbatim on the renamed Python PID1.
        probe=probe.replace("if __name__ == '__main__':", "if False:")
        for user in ('0','1000:1000'):
            p=subprocess.run(['docker','exec','--user',user,cid,'python3','-c',probe],capture_output=True,text=True,timeout=30)
            result[user]=dict(returncode=p.returncode,stdout=p.stdout,stderr=p.stderr)
        assert result['0']['returncode']!=0 and 'PermissionError' in result['0']['stderr']
        assert result['1000:1000']['returncode']==0
        proof=json.loads(result['1000:1000']['stdout'])
        assert proof['pid']==1 and proof['start_ticks']>0
        result['status']='ROOT_RED_RUNTIME_UID_GREEN'
    finally:
        checked=json.loads(subprocess.check_output(['docker','inspect',cid],timeout=30))[0]
        assert checked['Config']['Labels']['nightcap.rounding-world-probe']==token
        subprocess.run(['docker','rm','-f',cid],check=True,stdout=subprocess.PIPE,timeout=30)
        result['disposable_removed']=True
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--execute',action='store_true');a=p.parse_args()
    assert a.execute,'Explicit diagnostic execution required'
    value=run()
    with (HERE/'world-probe-permission-proof.json').open('x',encoding='utf8') as f:json.dump(value,f,indent=2);f.write('\n')
    print(json.dumps(value))
