"""One-shot authorized production start, explicit status, and verified collection."""
import argparse,hashlib,json,subprocess
from pathlib import Path
from control import SSH
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
STAGE='/opt/nightcap/releases/classic-balance-20261204-v2'
UNIT='nightcap-classic-balance-20261204-activate'

def remote(code):
    p=subprocess.run([*SSH,'sudo -n python3 -'],input=code.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600)
    if p.returncode:raise RuntimeError(p.stderr.decode(errors='replace')[-2500:])
    return json.loads(p.stdout)

def start():
    assert not (HERE/'activation-job.json').exists(),'Existing job; use status or collect, never replay'
    local=json.loads((HERE.parent/'local/local-verified.json').read_bytes())
    assert local['result']=='PASS' and local['admission_open'] and local['workers']==12
    main=subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip()
    subprocess.run(['git','merge-base','--is-ancestor','aea74f885',main],cwd=ROOT,check=True)
    code=f'''import hashlib,json,os,subprocess
from pathlib import Path
p=Path({STAGE!r});unit={UNIT!r};m=json.loads((p/'manifest.json').read_bytes());pre=json.loads((p/'preflight.json').read_bytes())
assert pre['result']=='PASS' and pre['manifest']==hashlib.sha256((p/'manifest.json').read_bytes()).hexdigest()
assert not (p/'evidence/activation').exists(),'Never replay activation'
assert subprocess.check_output(['systemctl','show',unit,'--property=LoadState','--value'],text=True).strip()=='not-found'
os.umask(0o077)
with (p/'activation-request.json').open('x') as f:
 json.dump(dict(unit=unit,main={main!r},manifest=pre['manifest']),f);f.flush();os.fsync(f.fileno())
fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY)
try:os.fsync(fd)
finally:os.close(fd)
subprocess.run(['systemd-run','--unit='+unit,'--collect','--property=WorkingDirectory=/opt/nightcap/deploy/production','python3',str(p/'release.py'),'activate'],check=True,stdout=subprocess.DEVNULL)
print(json.dumps(dict(unit=unit,main={main!r},build_source=m['source'],status='started; verify separately')))
'''
    result=remote(code)
    with (HERE/'activation-job.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.write('\n')
    return result

def status():
    code=f'''import json,subprocess
from pathlib import Path
p=Path({STAGE!r});unit={UNIT!r};a=p/'evidence/activation'
state=subprocess.run(['systemctl','show',unit,'--property=ActiveState,SubState,Result,ExecMainStatus,LoadState'],capture_output=True,text=True).stdout.splitlines()
result=dict(unit=state,receipts=sorted(x.name for x in a.glob('*.json')) if a.exists() else [])
result['request_recorded']=(p/'activation-request.json').exists()
if (a/'deployed.json').exists():result['deployed']=json.loads((a/'deployed.json').read_bytes())
result['log_tail']=subprocess.run(['journalctl','-u',unit,'-n','12','--no-pager'],capture_output=True,text=True).stdout[-2000:]
print(json.dumps(result))
'''
    result=remote(code);(HERE/'activation-status.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    return result

def collect():
    main=json.loads((HERE/'activation-job.json').read_bytes())['main']
    code=f'''import json,subprocess
from pathlib import Path
p=Path({STAGE!r})
result=json.loads(subprocess.check_output(['python3',str(p/'release.py'),'verify'],cwd='/opt/nightcap/deploy/production'))
result.update(result='PASS',player_qa='open',main={main!r})
print(json.dumps(result))
'''
    result=remote(code)
    with (HERE/'production-verified.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.write('\n')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['start','status','collect']);a=p.parse_args()
    print(json.dumps({'start':start,'status':status,'collect':collect}[a.action]()))
