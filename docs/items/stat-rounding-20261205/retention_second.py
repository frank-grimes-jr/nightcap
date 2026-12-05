import sys,base64,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'));from activate_job import remote
payload=base64.b64encode(Path(__file__).with_name('retention_second_remote.py').read_bytes()).decode()
code="import base64,sys;sys.argv=['retention_second_remote.py',"+repr(sys.argv[1])+"];exec(compile(base64.b64decode("+repr(payload)+"),'retention_second_remote.py','exec'))"
result=remote(code);Path(__file__).with_name('retention-second-'+sys.argv[1]+'.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

