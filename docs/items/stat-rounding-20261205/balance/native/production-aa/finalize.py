"""Verify post-build source immutability and attach fresh AA layout provenance."""
import json,sys
from pathlib import Path
sys.path.insert(0,'/tmp/nightcap-stat-rounding-aa-20261205')
import build as b
N=b.N;S=b.S;B=b.B
report=json.loads((N/'build.json').read_bytes());pins=json.loads((N/'baseline-inputs.json').read_bytes())
if set(report['binaries'])==set(b.PINS):
    assert all(report['binaries'][k]==b.PINS[k] for k in ('world','shared_memory'))
    report['receipt_before_schema_correction_sha256']=b.sha(N/'build.json')
    report['binaries']={'zone':report['binaries']['zone']}
assert set(report['binaries'])=={'zone'}
report['preserved_binaries']={k:v for k,v in b.PINS.items() if k!='zone'}
assert report['status']=='PASS' and b.sha(S/'native-build.json')==pins['shipping_receipt_sha256']
shipping=json.loads((S/'native-build.json').read_bytes())
for name,value in shipping['input_manifest'].items():
    assert b.sha(b.SOURCE/name)==value['compiled_source_sha256'],name
assert b.sha(b.SOURCE/'zone/dungeon_service.cpp')==pins['source_sha256']
assert b.sha(b.SOURCE/'common/item_data.h')==pins['item_data_sha256']
cmd=pins['commands']['compile'];assert b.sha(Path(cmd[cmd.index('-include-pch')+2]))==pins['pch_sha256']
for h,(old,new) in b.HEADERS.items():assert b.sha(b.SOURCE/'common'/h)==old and b.sha(N/h)==new
for p,pin in pins['inputs'].items():assert b.sha(p)==pin,p
for p,pin in report['link_inputs'].items():assert b.sha(p)==pin,p
for name,pin in b.PINS.items():assert b.sha(B/'bin'/name)==pin,name
assert b.sha(N/'after/zone')==report['binaries']['zone']
assert json.loads((N/'aa-item-layout.json').read_bytes())==json.loads((N/'item-layout.json').read_bytes())
report.update(source_immutability='PASS',
    layout_receipt_sha256=b.sha(N/'aa-item-layout-receipt.json'),
    finalization_source_sha256=b.sha(N/'finalize.py'),
    shipping_receipt_sha256=pins['shipping_receipt_sha256'],
    released_main_reference='7339d404990a5631cfc3f9787888570dc1be65ba',
    shipping_image='sha256:b92fdb4f526630047379345918687e846ab8c26d292dafd641ad07486e1bc946')
b.write(N/'build.json',report)
print(json.dumps({k:v for k,v in report.items() if k!='link_inputs'}))
