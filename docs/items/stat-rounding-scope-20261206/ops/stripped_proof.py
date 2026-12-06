"""Fail-closed verification of this release's reviewed optional ELF postprocess."""
import hashlib
import json

PROOF_FILES=('strip-proof.json','original-build.json','original-operator-build.json','original-item-layout-receipt.json')
REVIEWED={
    'strip-proof.json':'85968091bb1d78c212c450ae9625888c95eea6be077f44036fb2900ceedb5fba',
    'original-build.json':'b5de47064f4d54076c6f95ec7b57d1af1659f941ed4b72d7062e99eaf2545fe6',
    'original-operator-build.json':'c74de63991a2d78a598e8170d83df60ba9a055ea551c85a7808861eead203a55',
    'original-item-layout-receipt.json':'d30506f601590789ec96e81153aa296fb62fe3685b6a218311c96e6f43912793',
    'strip_successor.py':'2ea2a03efdc21c95f7c699db06adc04d6b6166cec62985da5f9b7cde26f8c006',
}

def digest(raw):return hashlib.sha256(raw).hexdigest()

def validate(files):
    """Return proof identity; never execute transferred code or trust rehashed claims."""
    for name,pin in REVIEWED.items():
        assert name in files and digest(files[name])==pin,'Unreviewed strip evidence: '+name
    proof=json.loads(files['strip-proof.json']);native=json.loads(files['original-build.json'])
    original=json.loads(files['original-operator-build.json']);layout=json.loads(files['original-item-layout-receipt.json'])
    operator=json.loads(files['candidate-build.json']);typed=json.loads(files['layout-provenance.json'])
    pin=digest(files['strip-proof.json']);zone=digest(files['zone'])
    assert proof['status']==native['status']==original['status']==layout['status']=='PASS'
    assert proof['input_zone_sha256']==native['candidate']==original['candidate']==original['binaries']['zone']==layout['candidate_zone_sha256']
    assert proof['zone_sha256']==zone and proof['output_bytes']==len(files['zone'])
    assert 0<proof['output_bytes']<proof['input_bytes'] and proof['command']==['objcopy','--strip-debug']
    for key in ('program_headers_unchanged','dynamic_symbols_unchanged','dependencies_unchanged','allocated_mutation_rejected'):
        assert proof[key] is True,key
    assert proof['allocated_sections_unchanged']==30 and proof['missing_config_smoke']=='PASS before database connection'
    assert proof['removed_sections'] and all(n.startswith('.debug') for n in proof['removed_sections'])
    assert set(proof['changed_load_header_metadata_offsets'])<=set(range(40,48))|set(range(60,64))
    assert len(proof['load_segments'])==4 and any(s['flags']&1 for s in proof['load_segments'])
    assert proof['source_sha256']==digest(files['strip_successor.py'])
    for key,name in [('original_native_receipt_sha256','original-build.json'),
                     ('original_operator_receipt_sha256','original-operator-build.json'),
                     ('original_layout_receipt_sha256','original-item-layout-receipt.json')]:
        assert proof[key]==digest(files[name]),key
    assert native['exact_baseline_reproduced'] and native['retained_inputs_unchanged'] and native['retained_inputs']==143
    assert native['tests']['positive_contracts_per_arm']==569 and native['tests']['negative_mutations']==60407
    assert original['full_receipt_sha256']==layout['full_native_receipt_sha256']==digest(files['original-build.json'])
    assert original['layout_receipt_sha256']==digest(files['original-item-layout-receipt.json'])
    expected=dict(original)
    expected.update(candidate=zone,binaries={'zone':zone},unstripped_candidate_zone_sha256=proof['input_zone_sha256'],
                    post_link_strip_proof_sha256=pin,layout_receipt_sha256=digest(files['layout-provenance.json']),
                    artifact_directory=operator['artifact_directory'],scope=operator['scope'])
    assert operator==expected,'Derived operator changed more than postprocessing metadata'
    expected=dict(layout)
    expected.update(candidate_zone_sha256=zone,unstripped_candidate_zone_sha256=proof['input_zone_sha256'],
                    post_link_strip_proof_sha256=pin,original_layout_receipt_sha256=digest(files['original-item-layout-receipt.json']),
                    scope=typed['scope'])
    assert typed==expected,'Derived layout changed compiled provenance or layout'
    assert typed['layout_sha256']==operator['item_layout_sha256']==digest(files['layout.json'])
    assert operator['cache_validator_sha256']==digest(files['cache-validator'])
    return dict(kind='reviewed-objcopy-strip-debug',proof_sha256=pin,
                compiled_zone_sha256=proof['input_zone_sha256'],packaged_zone_sha256=zone,
                original_native_receipt_sha256=digest(files['original-build.json']))
