"""Attach explicit paired-content provenance without rebuilding or installing."""
import hashlib,json,sys
from pathlib import Path
R=Path('/tmp/nightcap-balance-classic-20261204');N=R/'rounding-20261205/native'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
target=sys.argv[1];assert target in ('local','production')
root=N/target;p=root/'build.json';report=json.loads(p.read_bytes())
assert report['status']=='PASS' and sha(root/'after/zone')==report['binaries']['zone']
assert sha(N/'build.py')==report['source_sha256']
assert sha(root/'after/cache_validator')==report['cache_validator_sha256']
sys.path.insert(0,'/work/ascended-seven');import native
report['smoke']=native.smoke(root/'after/zone')
report.update(before_runtime_contract_sha256=sha(N/'before-runtime-contract.json'),
              before_last_lantern_catalog_sha256=sha(N/'lantern-before.json'),
              shared_memory_sha256=sha(R/'shared_memory'),
              item_data_header_sha256=sha(Path('/tmp/nightcap-raid-augments-shipping-20261112-v3/source/common/item_data.h')),
              receipt_completion_source_sha256=sha(N/'finish_receipts.py'),
              regression_source_sha256=sha(N/'contract_test.cpp'),validator_source_sha256=sha(N/'cache_validator.cpp'))
p.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='link_inputs'}))
