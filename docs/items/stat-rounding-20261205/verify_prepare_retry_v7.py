"""Pure authenticated retry resolution. Input values are exact retained file bytes."""
import hashlib,json,re
PIN='8fc3ca8c6cdd9959ec25354d7a6e0a04b6f607e9ae14008b554912baead16b29'
BUILT='0c8d2d6d7a8e66655d2ca1da87fd89a7a68aff65ba346a5a8f7aba2b2def443f'
REQUEST='a6af52e33a6fe5c76afae8b2e912b8cadb1dfdd1c2efa479de78a232053cb9c7'
HELPER='5e09a5fa62b11a1108530f870947e7a3daa83096b45e4483bd39daee79a81bde'
IMAGE='sha256:cecb1364044201d147304b199f4c853057ebd218f3eaf8f5971a8cef751fb12d'
UNIT='nightcap-item-rounding-20261205-prepare-v7-retry1'

def verify(files):
    required={'manifest','image_built','original_request','failed_log','helper','request','started','terminal','prepared'}
    assert set(files)==required
    hashes={k:hashlib.sha256(v).hexdigest() for k,v in files.items()}
    assert hashes['manifest']==PIN and hashes['image_built']==BUILT and hashes['original_request']==REQUEST and hashes['helper']==HELPER
    request,started,terminal,prepared=(json.loads(files[k]) for k in ('request','started','terminal','prepared'))
    assert request['unit']==UNIT and request['manifest_sha256']==PIN and request['helper_sha256']==HELPER
    assert re.fullmatch('[0-9a-f]{40}',request['reviewed_source'])
    assert request['failed_log_sha256']==hashes['failed_log']
    assert files['failed_log'].endswith(b'AssertionError: Insufficient measured database/archive headroom\n')
    assert started==dict(manifest=PIN,image_built=BUILT,original_request=REQUEST,request_sha256=hashes['request'],helper_sha256=HELPER)
    assert terminal==dict(status='PASS',prepared_sha256=hashes['prepared'],manifest=PIN,image=IMAGE)
    assert prepared['manifest']==PIN and prepared['image']==IMAGE
    assert json.loads(files['image_built'])['image']==IMAGE
    assert len(prepared['rehearsal']['timings'])==4
    return dict(status='PASS',unit=UNIT,hashes=hashes,manifest_sha256=PIN,prepared_sha256=hashes['prepared'],image=IMAGE,reviewed_source=request['reviewed_source'],
                scope='Authenticated completed isolated retry; original failed attempt retained; no activation claim')
