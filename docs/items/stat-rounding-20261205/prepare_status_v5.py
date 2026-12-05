"""Read-only rehearsal status; never starts/replays a job."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'));from activate_job import remote
code='''import json,subprocess
from pathlib import Path
stage=Path('/mnt/archive/item-stat-rounding-20261205/release-production-v5');unit='nightcap-item-rounding-20261205-prepare-v5'
s=subprocess.check_output(['systemctl','show',unit,'--property=ActiveState,SubState,Result,ExecMainStatus,LoadState'],text=True).splitlines()
r=dict(unit=s,prepared=(stage/'prepared.json').exists(),rehearsal=(stage/'rehearsal.json').exists())
if r['prepared']:
 d=json.loads((stage/'prepared.json').read_bytes());r.update(result='PASS',rehearsal=d['rehearsal'],storage=d['storage'])
elif not any(x=='ActiveState=active' or x=='ActiveState=activating' for x in s):r['log_tail']=(stage/'prepare.log').read_text(errors='replace')[-2500:]
print(json.dumps(r))
'''
r=remote(code);Path(__file__).with_name('production-paired-v5-prepare-status.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))


