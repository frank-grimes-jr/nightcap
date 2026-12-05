"""Run one explicit LocalDev stage action, retaining bounded output as evidence."""
import sys,subprocess,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];art=ROOT/'artifacts/stat-rounding-20261205';stage=art/'release-local-v3';action=sys.argv[1]
assert action in ('prepare','verify')
log=art/('local-'+action+'-v3.log')
with log.open('xb') as f:p=subprocess.run([sys.executable,str(stage/'release.py'),action],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
if p.returncode:
 print(log.read_text(errors='replace')[-2600:]);raise SystemExit(p.returncode)
if action=='prepare':
 d=json.loads((stage/'prepared.json').read_bytes());print(json.dumps(dict(result='PASS',image=d['image'],rehearsal=d['rehearsal'],storage=d['storage'])))
else:print('PASS local read-only post-open verification')

