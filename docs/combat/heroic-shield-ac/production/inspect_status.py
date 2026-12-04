"""Read only the release unit state and recent log, including during stopped backup."""
import control
code="""import json,subprocess
from pathlib import Path
p=Path('/opt/nightcap/releases/heroic-shield-ac-20261204-v1')
state=subprocess.check_output(['systemctl','show','nightcap-heroic-shield-ac-20261204-v1-activate','--property=LoadState,ActiveState,Result,ExecMainStatus'],text=True)
log=p/'activate.log'
print(json.dumps(dict(state=state.splitlines(),log=log.read_text()[-3500:] if log.exists() else '',receipts=sorted(str(x.relative_to(p)) for x in (p/'evidence').rglob('*.json')))))
"""
print(control.remote(code))
