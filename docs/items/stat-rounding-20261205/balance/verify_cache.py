"""Verify all 24 rounded fields in the isolated native cache after the run."""
import hashlib,json,mmap,struct
from pathlib import Path
R=Path('/tmp/nightcap-balance-classic-20261204');N=R/'rounding-20261205'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
layout=json.loads((N/'item-layout.json').read_bytes())
inputs=json.loads((N/'input.json').read_bytes())
receipt=json.loads((N/'results-after/receipt.json').read_bytes())
assert sha(R/'shared/items')==receipt['caches']['items']
assert sha(N/'input.json')==receipt['input_sha256']
checked=0
with (R/'shared/items').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as cache:
    payload,slots,capacity,used=struct.unpack_from('<IIII',cache)
    assert len(cache)==payload+8==20+slots*4+layout['size']*capacity
    for ident,vector in inputs['vectors'].items():
        ident=int(ident);index=struct.unpack_from('<I',cache,16+ident*4)[0];assert index<used
        offset=16+slots*4+layout['size']*index
        assert struct.unpack_from('<I',cache,offset+layout['ID'])[0]==ident
        assert len(vector['after'])==24
        for name,value in vector['after'].items():
            field=layout['fields'][name]
            if field['format']=='b':value=(value+128)%256-128
            assert struct.unpack_from('<'+field['format'],cache,offset+field['offset'])[0]==value
            checked+=1
result=dict(arm='after',items=len(inputs['vectors']),fields_checked=checked,
            cache_sha256=sha(R/'shared/items'),input_sha256=sha(N/'input.json'),
            layout_sha256=sha(N/'item-layout.json'),source_sha256=sha(N/'verify_cache.py'))
(N/'cache-field-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
