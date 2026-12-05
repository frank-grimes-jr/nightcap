import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'));from activate_job import remote
code='''import json,os,subprocess,stat
from pathlib import Path
src=Path('/opt/nightcap/releases/augment-audit-20261106-v1');cap=json.loads(Path('/mnt/archive/item-stat-rounding-20261205/capture-support-v2/baseline.json').read_bytes())
helpers=[p for p in cap['helpers'] if Path(p).is_relative_to(src)]
ids=subprocess.check_output(['docker','ps','-q'],text=True).split();mounts=[]
for ident in ids:
 d=json.loads(subprocess.check_output(['docker','inspect',ident]))[0]
 mounts += [d['Name'] for m in d['Mounts'] if str(m.get('Source','')).startswith(str(src))]
files=list(src.rglob('*'));special=[str(p.relative_to(src)) for p in files if p.is_symlink() or not (p.is_file() or p.is_dir())]
print(json.dumps(dict(source=str(src),helper_references=helpers,active_mounts=mounts,special_entries=special,files=sum(p.is_file() for p in files),directories=sum(p.is_dir() for p in files))))
'''
print(json.dumps(remote(code),indent=2))

