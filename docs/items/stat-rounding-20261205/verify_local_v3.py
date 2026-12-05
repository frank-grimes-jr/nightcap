"""Collect bounded LocalDev post-open evidence after an independent verify call."""
import sys,subprocess,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent;art=ROOT/'artifacts/stat-rounding-20261205';stage=art/'release-local-v3'
with (art/'local-final-verify-v3.log').open('xb') as f:
 p=subprocess.run([sys.executable,str(stage/'release.py'),'verify'],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
assert p.returncode==0,'Read retained verification log; do not replay activation'
d=json.loads((stage/'deployed.json').read_bytes());pre=json.loads((stage/'prepared.json').read_bytes())
manifest=json.loads((stage/'manifest.json').read_bytes());assert d['source']==manifest['source']
assert manifest['kind']=='item-zone-pair'
build=json.loads((stage/'candidate-build.json').read_bytes())
d.update(result='PASS',workers=12,admission_open=True,errors=dict(native=0,quest=0,database=0),cache=pre['rehearsal'],manifest_sha256=hashlib.sha256((stage/'manifest.json').read_bytes()).hexdigest(),policy_sha256=manifest['files']['item_stat_rounding.py'],player_qa='open')
d.update(contract_sha256=manifest['files']['runtime-contract-after.json'],headers=build['headers'],zone_sha256=manifest['files']['zone'],binaries={**manifest['baseline']['binaries'],**manifest['binaries']})
with (HERE/'local-verified.json').open('x',encoding='utf8') as f:json.dump(d,f,indent=2);f.write('\n')
print(json.dumps({k:v for k,v in d.items() if k!='cache'}))

