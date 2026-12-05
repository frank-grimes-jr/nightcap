"""Collect independent v7 proof using exact rounded historical expectations.

No activation, admission, SQL mutation or image selection. Only a new archived
verifier source and an exclusive local verification receipt are written.
"""
import base64,hashlib,json,subprocess
from pathlib import Path
import activate_production_v7 as original
from control import SSH

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def collect():
    output=HERE/'ops/production-verified.json'
    assert not output.exists(), 'Independent receipt already exists'
    package=ROOT/'artifacts/stat-rounding-20261205/release-production-v7'
    expected=original.binding.sha(package/'manifest.json')
    reviewed,_,_=original.binding.package(package)
    main=original.binding.sources(reviewed,ROOT)
    resolution,retry_source=original.local_retry(main)
    adapter=HERE/'verify_rounded_production_v1.py'
    source=adapter.read_bytes();source_hash=hashlib.sha256(source).hexdigest()
    revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    relative=adapter.relative_to(ROOT).as_posix()
    assert subprocess.check_output(['git','show',revision+':'+relative],cwd=ROOT)==source, 'Commit reviewed verifier before use'
    code=f'''import base64,hashlib,json,subprocess,sys
from pathlib import Path
p=Path({original.STAGE!r})
assert hashlib.sha256((p/'manifest.json').read_bytes()).hexdigest()=={expected!r}
assert (p/'deployed.json').is_file() and not (p/'held.json').exists()
state=subprocess.check_output(['systemctl','show',{original.UNIT!r},'--property=ActiveState','--value'],text=True).strip()
assert state not in ('active','activating','deactivating')
{original.retry_auth_code(resolution,retry_source)}
request=json.loads((p/'activation-request.json').read_bytes())
assert request['retry_resolution']==retry_resolution and request['retry_verifier_sha256']=={hashlib.sha256(retry_source).hexdigest()!r}
support=p.parent/'verify-rounded-v7-v1'
support.mkdir(exist_ok=True)
assert support.is_dir() and not support.is_symlink()
target=support/'verify_rounded_production_v1.py'
source=base64.b64decode({base64.b64encode(source).decode()!r},validate=True)
assert hashlib.sha256(source).hexdigest()=={source_hash!r}
if target.exists():
 assert target.is_file() and not target.is_symlink() and target.read_bytes()==source
else:
 with target.open('xb') as stream:stream.write(source)
result=subprocess.run(['python3',str(target),'--manifest-sha256',{expected!r}],capture_output=True,text=True,timeout=900)
if result.returncode:raise RuntimeError(result.stderr[-2400:])
verification=json.loads(result.stdout)
assert verification['status']=='PASS' and verification['adapter_sha256']=={source_hash!r} and verification['workers']==12
d=json.loads((p/'deployed.json').read_bytes());m=json.loads((p/'manifest.json').read_bytes());pre=json.loads((p/'prepared.json').read_bytes())
assert verification['manifest_sha256']=={expected!r} and verification['deployed_sha256']==hashlib.sha256((p/'deployed.json').read_bytes()).hexdigest()
assert d['image']==pre['image'] and d['source']==m['source'] and d['definitions']==pre['rehearsal']['changed']==216965
assert m['source_provenance']=={reviewed['source_provenance']!r} and m['source_semantics']=={original.binding.SEMANTICS!r}
assert pre['manifest']=={expected!r}
d.update(result='PASS',workers=12,gateway_open=True,errors=dict(native=0,quest=0,database=0),binaries={{**m['baseline']['binaries'],**m['binaries']}},cache=pre['rehearsal'],main=request['main'],manifest_sha256={expected!r},contract_sha256=m['files']['runtime-contract-after.json'],player_qa='open',source_provenance=m['source_provenance'],source_semantics=m['source_semantics'],aa_catalog_preservation=verification['aa_catalog_preservation'],retry_resolution=retry_resolution,retry_verifier_sha256={hashlib.sha256(retry_source).hexdigest()!r},independent_verification=verification,verification_source={revision!r},balance_scope='Deployment and preservation only; current-AA balance evidence is recorded separately')
print(json.dumps(d))
'''
    transport=subprocess.run([*SSH,'sudo -n python3 -'],input=code.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200)
    if transport.returncode:raise RuntimeError(transport.stderr.decode(errors='replace')[-2500:])
    result=json.loads(transport.stdout)
    subprocess.run(['git','merge-base','--is-ancestor',resolution['reviewed_source'],result['main']],cwd=ROOT,check=True)
    with output.open('x',encoding='utf8') as stream:json.dump(result,stream,indent=2);stream.write('\n')
    print(json.dumps({k:result[k] for k in ('result','workers','gateway_open','image','definitions','verification_source')}))

if __name__=='__main__':collect()
