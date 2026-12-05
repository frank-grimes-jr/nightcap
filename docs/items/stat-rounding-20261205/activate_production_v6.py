"""One-shot authorized production activation and separate read-only evidence."""
import argparse,json,subprocess,sys,hashlib
from pathlib import Path
import paired_binding_v6 as binding
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'));from activate_job import remote
STAGE='/mnt/archive/item-stat-rounding-20261205/release-production-v6';UNIT='nightcap-item-rounding-20261205-activate-v6'
def start():
 local=json.loads((HERE/'local-verified.json').read_bytes());assert local['result']=='PASS' and local['workers']==12 and local['admission_open']
 assert not (HERE/'paired-v6-activation-job.json').exists(),'Existing intent; inspect status, never replay'
 production_manifest_path=ROOT/'artifacts/stat-rounding-20261205/release-production-v6/manifest.json'
 production_manifest,production_build,_=binding.package(production_manifest_path.parent)
 expected_manifest=hashlib.sha256(production_manifest_path.read_bytes()).hexdigest()
 local_manifest_path=ROOT/'artifacts/stat-rounding-20261205/release-local-v3/manifest.json'
 local_manifest=binding.manifest_files(local_manifest_path.parent)
 source=production_manifest['source']
 binding.local_binding(local,local_manifest,production_manifest,production_build,hashlib.sha256(local_manifest_path.read_bytes()).hexdigest())
 main=binding.sources(production_manifest,ROOT)
 code=f'''import sys,json,subprocess,hashlib
from pathlib import Path
p=Path({STAGE!r});sys.path.insert(0,str(p))
assert hashlib.sha256((p/'manifest.json').read_bytes()).hexdigest()=={expected_manifest!r}
manifest=json.loads((p/'manifest.json').read_bytes())
for name,pin in manifest['files'].items():
 assert Path(name).name==name and (p/name).is_file() and not (p/name).is_symlink() and hashlib.sha256((p/name).read_bytes()).hexdigest()==pin
import release_core as release
from aa_preserving_runtime import Runtime
m=release.manifest();assert m['source']=={source!r};pre=json.loads((p/'prepared.json').read_bytes());assert pre['manifest']==hashlib.sha256((p/'manifest.json').read_bytes()).hexdigest()=={expected_manifest!r}
assert not (p/'activation-request.json').exists() and not (p/'activation-started.json').exists()
assert subprocess.check_output(['systemctl','show',{UNIT!r},'--property=LoadState','--value'],text=True).strip()=='not-found'
assert m['source_provenance']=={production_manifest['source_provenance']!r}
rt=Runtime(p,m,release.save);rt.assert_open_zero();rt.check_locks();rt.storage()
current=rt.snapshot();rt.compare(current,pre['baseline']);assert current['started']==pre['baseline']['started'] and current['workers']==pre['baseline']['workers']
release.save('activation-request.json',dict(unit={UNIT!r},main={main!r},source=m['source'],source_provenance=m['source_provenance'],manifest=pre['manifest'],local_verified_sha256={hashlib.sha256((HERE/'local-verified.json').read_bytes()).hexdigest()!r}))
subprocess.run(['systemd-run','--unit='+{UNIT!r},'--collect','--property=WorkingDirectory='+str(p),'--property=StandardOutput=append:'+str(p/'activation.log'),'--property=StandardError=append:'+str(p/'activation.log'),'python3',str(p/'release.py'),'activate'],check=True,stdout=subprocess.DEVNULL)
print(json.dumps(dict(unit={UNIT!r},main={main!r},source=m['source'],source_provenance=m['source_provenance'],status='started; verify separately')))
'''
 d=remote(code)
 with (HERE/'paired-v6-activation-job.json').open('x',encoding='utf8') as f:json.dump(d,f,indent=2);f.write('\n')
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
 d=remote(code);(HERE/'paired-v6-activation-status.json').write_text(json.dumps(d,indent=2)+'\n');return d

def collect():
 assert not (HERE/'ops/production-verified.json').exists()
 package=ROOT/'artifacts/stat-rounding-20261205/release-production-v6'
 expected_manifest=binding.sha(package/'manifest.json')
 reviewed,_,_=binding.package(package)
 code=f'''import json,subprocess,hashlib
from pathlib import Path
p=Path({STAGE!r});assert hashlib.sha256((p/'manifest.json').read_bytes()).hexdigest()=={expected_manifest!r};assert (p/'deployed.json').exists() and not (p/'held.json').exists()
state=subprocess.check_output(['systemctl','show',{UNIT!r},'--property=ActiveState','--value'],text=True).strip();assert state not in ('active','activating','deactivating')
r=subprocess.run(['python3',str(p/'release.py'),'verify'],capture_output=True,text=True,timeout=900)
if r.returncode:raise RuntimeError(r.stderr[-2400:])
d=json.loads((p/'deployed.json').read_bytes());m=json.loads((p/'manifest.json').read_bytes());pre=json.loads((p/'prepared.json').read_bytes())
assert m['source_provenance']=={reviewed['source_provenance']!r} and m['source_semantics']=={binding.SEMANTICS!r}
import sys;sys.path.insert(0,str(p))
from aa_catalog_check import check
aa=check(p,{expected_manifest!r});assert aa['status']=='PASS'
assert pre['manifest']=={expected_manifest!r}
d.update(result='PASS',workers=12,gateway_open=True,errors=dict(native=0,quest=0,database=0),binaries={{**m['baseline']['binaries'],**m['binaries']}},cache=pre['rehearsal'],main=json.loads((p/'activation-request.json').read_bytes())['main'],manifest_sha256=hashlib.sha256((p/'manifest.json').read_bytes()).hexdigest(),contract_sha256=m['files']['runtime-contract-after.json'],player_qa='open',source_provenance=m['source_provenance'],source_semantics=m['source_semantics'],aa_catalog_preservation=aa,balance_scope='Deployment and preservation only; current-AA balance evidence is recorded separately')
print(json.dumps(d))
'''
 d=remote(code)
 with (HERE/'ops/production-verified.json').open('x',encoding='utf8') as f:json.dump(d,f,indent=2);f.write('\n')
 return {k:v for k,v in d.items() if k!='cache'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=('start','status','collect'));a=p.parse_args();print(json.dumps(globals()[a.action]()))


