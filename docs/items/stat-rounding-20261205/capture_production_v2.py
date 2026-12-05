"""Stage bounded read-only capture support on archive, collect public receipts."""
import sys,json,base64,hashlib,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'));from activate_job import remote
support=ROOT/'artifacts/stat-rounding-20261205/support-local-v2'
files={p.name:base64.b64encode(p.read_bytes()).decode() for p in support.iterdir() if p.is_file()}
assert files and all('/' not in n and '\\' not in n for n in files)
stage='/mnt/archive/item-stat-rounding-20261205/capture-support-v2'
code=f'''import base64,json,subprocess,os
from pathlib import Path
root=Path('/mnt/archive');assert root.is_mount()
stage=Path({stage!r});assert stage.resolve().is_relative_to(root.resolve()) and not stage.exists()
os.umask(0o077);stage.mkdir(parents=True)
for name,raw in {files!r}.items():
 assert Path(name).name==name
 (stage/name).write_bytes(base64.b64decode(raw))
p=subprocess.run(['python3',str(stage/'capture.py'),'--environment','production','--output',str(stage/'baseline.json'),'--items-output',str(stage/'preimages.json.gz')],capture_output=True,text=True,timeout=900)
if p.returncode:raise RuntimeError(p.stderr[-2500:])
print(json.dumps(dict(baseline=base64.b64encode((stage/'baseline.json').read_bytes()).decode(),preimages=base64.b64encode((stage/'preimages.json.gz').read_bytes()).decode(),summary=json.loads(p.stdout))))
'''
result=remote(code);out=ROOT/'artifacts/stat-rounding-20261205'
for key,name in [('baseline','production-baseline-v2.json'),('preimages','production-preimages-v2.json.gz')]:
 with (out/name).open('xb') as f:f.write(base64.b64decode(result[key]))
print(json.dumps(result['summary']))

