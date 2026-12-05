import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'));from activate_job import remote
code='''import json,subprocess
from pathlib import Path
root=Path('/opt/nightcap/releases');rows=[]
cap=json.loads(Path('/mnt/archive/item-stat-rounding-20261205/capture-support-v2/baseline.json').read_bytes())
for p in root.iterdir():
 if p.is_dir() and not p.is_symlink() and not any(Path(h).is_relative_to(p) for h in cap['helpers']):
  size=int(subprocess.check_output(['du','-s','-B1','-x',str(p)],text=True).split()[0]);rows.append(dict(name=p.name,bytes=size))
print(json.dumps(sorted(rows,key=lambda r:r['bytes'],reverse=True)[:8]))
'''
print(json.dumps(remote(code),indent=2))
