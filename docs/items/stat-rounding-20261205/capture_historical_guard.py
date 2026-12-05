"""Read authenticated retained helper files only; no database or runtime actions."""
import base64,hashlib,json,shlex,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'))
from control import SSH
code='''import base64,hashlib,json
from pathlib import Path
stage=Path('/mnt/archive/item-stat-rounding-20261205/release-production-v7')
assert hashlib.sha256((stage/'manifest.json').read_bytes()).hexdigest()=='8fc3ca8c6cdd9959ec25354d7a6e0a04b6f607e9ae14008b554912baead16b29'
current=json.loads((stage/'manifest.json').read_bytes())
old=Path('/opt/nightcap/releases/augment-audit-20261106-v1');manifest=json.loads((old/'manifest.json').read_bytes())
names=['rollout.py','manifest.json','item-preimages.json','zone-preimages.json']
files={}
for name in names:
 p=old/name;raw=p.read_bytes()
 if name!='manifest.json':assert hashlib.sha256(raw).hexdigest()==manifest['files'][name]
 if name=='rollout.py':assert hashlib.sha256(raw).hexdigest()==current['helpers'][str(p)]
 files[name]=base64.b64encode(raw).decode()
print(json.dumps(files))
'''
p=subprocess.run([*SSH,'sudo -n python3 -c '+shlex.quote(code)],capture_output=True,text=True,timeout=120)
if p.returncode:raise RuntimeError(p.stderr[-2000:])
dest=ROOT/'artifacts/stat-rounding-20261205/historical-augment-guard';dest.mkdir(exist_ok=True)
result={}
for name,value in json.loads(p.stdout).items():
    data=base64.b64decode(value,validate=True);path=dest/name
    if path.exists():assert path.read_bytes()==data
    else:
        with path.open('xb') as f:f.write(data)
    result[name]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
print(json.dumps(result))
