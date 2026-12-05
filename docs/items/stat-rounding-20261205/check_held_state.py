import sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[3]
stage=root/'artifacts/stat-rounding-20261205/release-local-v1'
sys.path.insert(0,str(stage))
import release
from runtime import Runtime
rt=Runtime(stage,release.manifest(),lambda *a:None)
rt.assert_stopped()
actual=rt.saved();expected=json.loads((stage/'expected-boot-state.json').read_bytes())
assert actual==expected,'Post-failed-boot saved-state mismatch'
rt.ensure_locked_boot(json.loads((stage/'locked-boot.json').read_bytes()))
out=dict(result='PASS',stopped=True,saved_state_matches_expected_boot=True,locked_configuration=True)
(root/'docs/items/stat-rounding-20261205/held-state-check.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
