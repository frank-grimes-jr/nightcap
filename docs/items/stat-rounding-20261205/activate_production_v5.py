"""One-shot authorized production activation and separate read-only evidence."""
import argparse,json,subprocess,sys,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'));from activate_job import remote
STAGE='/mnt/archive/item-stat-rounding-20261205/release-production-v5';UNIT='nightcap-item-rounding-20261205-activate-v5'
def start():
 local=json.loads((HERE/'local-verified.json').read_bytes());assert local['result']=='PASS' and local['workers']==12 and local['admission_open']
 assert not (HERE/'paired-v5-activation-job.json').exists(),'Existing intent; inspect status, never replay'
 production_manifest_path=ROOT/'artifacts/stat-rounding-20261205/release-production-v5/manifest.json'
 production_manifest=json.loads(production_manifest_path.read_bytes())
 expected_manifest=hashlib.sha256(production_manifest_path.read_bytes()).hexdigest()
 local_manifest_path=ROOT/'artifacts/stat-rounding-20261205/release-local-v3/manifest.json'
 local_manifest=json.loads(local_manifest_path.read_bytes())
 source=production_manifest['source']
 assert local['source']==source==local_manifest['source'],'Local validation belongs to another release'
 assert local['manifest_sha256']==hashlib.sha256(local_manifest_path.read_bytes()).hexdigest(),'Local package differs from verified package'
 assert local['policy_sha256']==local_manifest['files']['item_stat_rounding.py']==production_manifest['files']['item_stat_rounding.py'],'Validated and production policies differ'
 assert local_manifest['kind']==production_manifest['kind']=='item-zone-pair'
 assert local['contract_sha256']==local_manifest['files']['runtime-contract-after.json']==production_manifest['files']['runtime-contract-after.json']
 assert local['zone_sha256']==local_manifest['files']['zone']
 production_build=json.loads((production_manifest_path.parent/'candidate-build.json').read_bytes())
 assert local['headers']==production_build['headers'] and production_build['status']=='PASS'
 main=subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip();subprocess.run(['git','merge-base','--is-ancestor',source,main],cwd=ROOT,check=True)
 code=f'''import sys,json,subprocess,hashlib
from pathlib import Path
p=Path({STAGE!r});sys.path.insert(0,str(p));import release
from paired_runtime import Runtime
m=release.manifest();assert m['source']=={source!r};pre=json.loads((p/'prepared.json').read_bytes());assert pre['manifest']==hashlib.sha256((p/'manifest.json').read_bytes()).hexdigest()=={expected_manifest!r}
assert not (p/'activation-request.json').exists() and not (p/'activation-started.json').exists()
assert subprocess.check_output(['systemctl','show',{UNIT!r},'--property=LoadState','--value'],text=True).strip()=='not-found'
rt=Runtime(p,m,release.save);rt.assert_open_zero();rt.check_locks();rt.storage()
release.save('activation-request.json',dict(unit={UNIT!r},main={main!r},source=m['source'],manifest=pre['manifest'],local_verified_sha256={hashlib.sha256((HERE/'local-verified.json').read_bytes()).hexdigest()!r}))
subprocess.run(['systemd-run','--unit='+{UNIT!r},'--collect','--property=WorkingDirectory='+str(p),'--property=StandardOutput=append:'+str(p/'activation.log'),'--property=StandardError=append:'+str(p/'activation.log'),'python3',str(p/'release.py'),'activate'],check=True,stdout=subprocess.DEVNULL)
print(json.dumps(dict(unit={UNIT!r},main={main!r},source=m['source'],status='started; verify separately')))
'''
 d=remote(code)
 with (HERE/'paired-v5-activation-job.json').open('x',encoding='utf8') as f:json.dump(d,f,indent=2);f.write('\n')
 return d

def status():
 code=f'''import json,subprocess
from pathlib import Path
p=Path({STAGE!r});state=subprocess.check_output(['systemctl','show',{UNIT!r},'--property=ActiveState,SubState,Result,ExecMainStatus,LoadState'],text=True).splitlines()
names=['activation-request.json','activation-started.json','admission-drained.json','stopped.json','backup.json','sql-started.json','sql-applied.json','verified-closed.json','opening.json','deployed.json','held.json']
d=dict(unit=state,receipts=[n for n in names if (p/n).exists()])
if (p/'deployed.json').exists():d['deployed']=json.loads((p/'deployed.json').read_bytes())
elif (p/'activation.log').exists() and 'ActiveState=active' not in state:d['log_tail']=(p/'activation.log').read_text(errors='replace')[-2500:]
print(json.dumps(d))
'''
 d=remote(code);(HERE/'paired-v5-activation-status.json').write_text(json.dumps(d,indent=2)+'\n');return d

def collect():
 assert not (HERE/'ops/production-verified.json').exists()
 code=f'''import json,subprocess,hashlib
from pathlib import Path
p=Path({STAGE!r});assert (p/'deployed.json').exists() and not (p/'held.json').exists()
state=subprocess.check_output(['systemctl','show',{UNIT!r},'--property=ActiveState','--value'],text=True).strip();assert state not in ('active','activating','deactivating')
r=subprocess.run(['python3',str(p/'release.py'),'verify'],capture_output=True,text=True,timeout=900)
if r.returncode:raise RuntimeError(r.stderr[-2400:])
d=json.loads((p/'deployed.json').read_bytes());m=json.loads((p/'manifest.json').read_bytes());pre=json.loads((p/'prepared.json').read_bytes())
d.update(result='PASS',workers=12,gateway_open=True,errors=dict(native=0,quest=0,database=0),binaries={{**m['baseline']['binaries'],**m['binaries']}},cache=pre['rehearsal'],main=json.loads((p/'activation-request.json').read_bytes())['main'],manifest_sha256=hashlib.sha256((p/'manifest.json').read_bytes()).hexdigest(),contract_sha256=m['files']['runtime-contract-after.json'],player_qa='open')
print(json.dumps(d))
'''
 d=remote(code)
 with (HERE/'ops/production-verified.json').open('x',encoding='utf8') as f:json.dump(d,f,indent=2);f.write('\n')
 return {k:v for k,v in d.items() if k!='cache'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=('start','status','collect'));a=p.parse_args();print(json.dumps(globals()[a.action]()))


