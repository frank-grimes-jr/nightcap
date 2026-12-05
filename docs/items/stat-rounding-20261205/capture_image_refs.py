"""Read only current Docker image selectors for exact paired-release rollback."""
import json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'))
from activate_job import remote
local=subprocess.check_output(['docker','inspect','akk-stack-eqemu-server-1','--format','{{.Config.Image}}'],text=True).strip()
code="""import sys,json
from pathlib import Path
p=Path('/mnt/archive/item-stat-rounding-20261205/release-production-v1')
sys.path.insert(0,str(p));from runtime import Runtime
m=json.loads((p/'manifest.json').read_bytes());rt=Runtime(p,m,lambda *a:None)
print(json.dumps({'reference':rt.state()['Config']['Image']}))
"""
production=remote(code)['reference']
out=ROOT/'artifacts/stat-rounding-20261205/paired-image-refs.json'
with out.open('x') as f:json.dump(dict(local=local,production=production),f,indent=2);f.write('\n')
print(json.dumps(dict(local=local,production=production)))
