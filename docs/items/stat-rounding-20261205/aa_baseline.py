"""Reviewed December 5 AA deployment pins, separate from rounding provenance."""
DELTA_SOURCE = 'e49a47ba8f0f845341b23c0a5698176b244cb93b'
BASELINE_SOURCE = '32313f239e7a385b71d6095b8b42b5d07689904a'
BASELINE_EVIDENCE_SOURCE = '7339d404990a5631cfc3f9787888570dc1be65ba'
IMAGE = 'sha256:b92fdb4f526630047379345918687e846ab8c26d292dafd641ad07486e1bc946'
BINARIES = dict(zone='1e116cbbc9bde7ac1ba580d737704d078cd6e89b130f9fbff479e1fcd026feef',
               world='7d064f3437c8198722c537a089a9df183bd877a25852c18bc3baf5ac99e51925',
               shared_memory='255d385170a6c13f6f646c680e4993e653cec3db12f348a505d153b60cca5e9c')
CACHE = dict(items='6956c15594c8ce80c4f22d04fe0dc33591ed81dde10e31fa412262fe6b1ae932',
             spells='b3f795a4fd8ecd24af6c72a7f510c3c72520e00984a3c5cf66a70b04bb5a14c3')
RUNTIME = {'quests/global/global_player.lua':'9ce21e9e78b1df796aaf992e730c2e4252fcf5e83fb8f5914ac7978089a154f6',
           'plugins/multiclass.pl':'f0ef6b8831e495653f22bf6d1d3d4bd79a0d43443a3d6c336ae4d2a2f0f811ba'}
CHANNEL = 'd0ee777df25d13b3226b17e385473739d11e5dd401076f1cffae763f2ad756ac'


def validate(baseline):
    assert baseline['image'] == IMAGE and baseline['restarts'] == 0
    for name, pin in BINARIES.items():
        assert baseline['binaries'][name] == pin, name
    assert baseline['cache'] == CACHE
    for name, pin in RUNTIME.items():
        assert baseline['runtime'][name] == pin, name
    assert baseline['publication']['channels']['channel.json'] == CHANNEL


def provenance(packaging_source):
    import re
    assert re.fullmatch('[0-9a-f]{40}', packaging_source)
    return dict(rounding_delta_source=DELTA_SOURCE, baseline_source=BASELINE_SOURCE,
                baseline_evidence_source=BASELINE_EVIDENCE_SOURCE, packaging_source=packaging_source)
