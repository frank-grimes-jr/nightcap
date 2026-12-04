"""Read-only final test-runtime verification and compact release receipt."""
import importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('completion',HERE/'resume_config_repair_v2.py')
c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
c.rt.initialize(c.STAGE,c.prior.save)
m=c.prior.manifest();pre=c.read('prepared.json');deployed=c.read('deployed.json')
assert deployed==c.read('config-repair-v2-deployed.json')
assert deployed['image']==pre['image']
actual=c.prior.verify(m,True,pre,closed=False)
assert actual['started']==c.read('config-repair-v2-verified-closed.json')['result']['started']
assert not c.rt.world('IsLocked')
assert actual['config_sha256']==c.read('locked-boot.json')['before']
errors=c.check_all_logs()
expiry=c.read('config-repair-v2-native-expiry.json')
result=dict(environment='local',result='PASS',source=m['source'],image=actual['image'],
            zone=actual['binaries']['zone'],workers=len(actual['workers']),
            cache=actual['cache'],item_rehearsal=pre['rehearsal'],errors=errors,
            admission_open=True,backup=deployed['backup'],
            expected_native_noncorpse_expiry=expiry['expired_noncorpse_rows'],
            configuration='original bytes restored; failed helper ownership repaired to runtime1000:1000 mode0600',
            player_qa='open',migration_replayed=False,player_data_restored=False)
with (HERE/'local-verified.json').open('x',encoding='utf8') as f:
    json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result))
