"""Read-only diagnosis of an interrupted upload; never starts or resumes prepare."""
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'docs/balance/classic-20261204/release'))
from control import SSH

package = ROOT/'artifacts/stat-rounding-20261205/release-production-v7'
expected = {p.name: dict(size=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in package.iterdir() if p.is_file()}
assert expected['manifest.json']['sha256'] == '8fc3ca8c6cdd9959ec25354d7a6e0a04b6f607e9ae14008b554912baead16b29'
code = '''import datetime,hashlib,json,subprocess
from pathlib import Path
stage=Path('/mnt/archive/item-stat-rounding-20261205/release-production-v7')
expected=EXPECTED
rows={}
for name,pin in expected.items():
 p=stage/name
 if not p.exists():rows[name]={'status':'missing'};continue
 assert p.is_file() and not p.is_symlink()
 size=p.stat().st_size
 digest=hashlib.sha256(p.read_bytes()).hexdigest()
 rows[name]=dict(size=size,sha256=digest,status='complete' if size==pin['size'] and digest==pin['sha256'] else 'partial-or-different')
unit=subprocess.run(['systemctl','show','nightcap-item-rounding-20261205-prepare-v7','--property=LoadState,ActiveState,SubState,Result,ExecMainStatus'],text=True,capture_output=True)
extra=[p.name for p in stage.iterdir() if p.name not in expected] if stage.exists() else []
print(json.dumps(dict(captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),stage_exists=stage.exists(),files=rows,extra=extra,unit=unit.stdout,unit_returncode=unit.returncode)))
'''.replace('EXPECTED', repr(expected))
p = subprocess.run([*SSH, 'sudo -n python3 -c '+shlex.quote(code)], capture_output=True, text=True, timeout=180)
if p.returncode:
    raise RuntimeError(p.stderr[-2000:])
result=json.loads(p.stdout)
dest=ROOT/'artifacts/stat-rounding-20261205/production-v7-upload-diagnosis.json'
with dest.open('x',encoding='utf8') as f: json.dump(result,f,indent=2); f.write('\n')
print(json.dumps(result))
