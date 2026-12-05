"""Offline builder for a new immutable paired zone/data stage; never upgrade v1."""
import argparse
import gzip
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0,str(ROOT/'tools'))
import package as base
from content import Policy, read, sha, validate_layout
from rounded_item_migration import generate
from contract_pair import validate
from lantern_contract import validate_pair


def package(destination,capture,preimages,forward,rollback,layout,layout_proof,
            before_contract,after_contract,lantern_before,lantern_after,zone,validator,build,source,archive,image_ref):
    assert not destination.exists() and re.fullmatch('[0-9a-f]{40}',source)
    captured = read(capture)
    environment = captured['environment']
    baseline = json.loads(json.dumps(captured['baseline']))
    image,old_zone = base.PINS[environment]
    assert baseline['image'] == image and baseline['binaries']['zone'] == old_zone
    policy = Policy(preimages)
    assert policy.data['image'] == image and captured['preimages_sha256'] == sha(preimages)
    for path,reverse in ((forward,False),(rollback,True)):
        assert gzip.decompress(path.read_bytes()).decode() == generate(policy.data,reverse=reverse)
    typed,typed_proof = read(layout),read(layout_proof)
    validate_layout(typed)
    assert typed_proof['layout_sha256'] == sha(layout)
    assert typed_proof['shared_memory_sha256'] == baseline['binaries']['shared_memory']
    assert typed_proof['paired_zone_sha256'] == old_zone
    proof = read(build)
    assert proof['baseline']['zone'] == old_zone and proof['binaries'] == {'zone':sha(zone)}
    assert proof['runtime_contract_sha256'] == sha(after_contract)
    assert proof['before_runtime_contract_sha256'] == sha(before_contract)
    assert proof['last_lantern_catalog_sha256'] == sha(lantern_after)
    assert proof['before_last_lantern_catalog_sha256'] == sha(lantern_before)
    assert proof['cache_validator_sha256'] == sha(validator)
    assert proof['shared_memory_sha256'] == baseline['binaries']['shared_memory']
    assert proof['item_data_header_sha256'] == typed_proof['header_sha256']
    changes = validate(read(before_contract),read(after_contract),policy)
    validate_pair(read(lantern_before),read(lantern_after))
    files = base.payloads()
    files['data_runtime.py'] = files.pop('runtime.py')
    files.pop('release.py')
    # The support-only capture script imports runtime; retain a forwarding module
    # with no side effects while the actual paired CLI imports paired_runtime.
    files['runtime.py'] = b'from data_runtime import *\n'
    files['release.py'] = (HERE/'paired_release.py').read_bytes()
    for name in ('paired_runtime.py','contract_pair.py','lantern_contract.py','world_start.py','public_float.py'):
        files[name] = (HERE/name).read_bytes()
    for name,path in {'preimages.json.gz':preimages,'forward.sql.gz':forward,'rollback.sql.gz':rollback,
        'layout.json':layout,'layout-provenance.json':layout_proof,'runtime-contract-before.json':before_contract,
        'runtime-contract-after.json':after_contract,'lantern-before.json':lantern_before,'lantern-after.json':lantern_after,
        'zone':zone,'cache-validator':validator,'candidate-build.json':build,'baseline-capture.json':capture}.items():
        files[name] = path.read_bytes()
    selector = None
    if environment == 'local':
        assert image_ref
        keys = [key for key in baseline['publication'] if key.replace('\\','/').endswith('/docker-compose.localdev-parity.yml')]
        assert len(keys) == 1
        key = keys[0]
        selector = dict(publication_key=key,before_sha256=baseline['publication'].pop(key))
    manifest = dict(kind='item-zone-pair',environment=environment,source=source,baseline=baseline,
        baseline_image_ref=image_ref or image,image_selector=selector,archive=archive,cache_bytes=captured['cache_bytes'],
        helpers=captured.get('helpers',{}),binaries=proof['binaries'],layout=typed,contract_delta=changes,
        files={name:hashlib.sha256(raw).hexdigest() for name,raw in files.items()})
    base.write_files(destination,files)
    (destination/'cache-validator').chmod(0o755)
    base.save(destination/'manifest.json',manifest)
    base.smoke(destination)
    return dict(environment=environment,baseline=image,zone=proof['binaries']['zone'],definitions=len(policy.ids),
                contract_delta=changes,manifest_sha256=sha(destination/'manifest.json'))


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    for name in ('destination','capture','preimages','forward','rollback','layout','layout-proof','before-contract',
                 'after-contract','lantern-before','lantern-after','zone','validator','build'):
        parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--source',required=True)
    parser.add_argument('--archive',required=True)
    parser.add_argument('--image-ref')
    args=parser.parse_args()
    print(json.dumps(package(args.destination,args.capture,args.preimages,args.forward,args.rollback,args.layout,
        args.layout_proof,args.before_contract,args.after_contract,args.lantern_before,args.lantern_after,args.zone,
        args.validator,args.build,args.source,args.archive,args.image_ref)))
