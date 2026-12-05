"""Offline packaging only. Captures, rehearsal and activation are separate actions."""
import argparse
import ast
import gzip
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / 'tools'))
from content import Policy, read, sha, validate_layout
from rounded_item_migration import generate

PINS = {
    'production': ('sha256:906dbf290c41d3b333dac82680ea1127728cf725f9ac50ec97a4e9fe8d119460',
                   '17ee7fc27f42381aac901fb4d8c34ae390c795d1527d9b1a6dd807f0e2fcc21a'),
    'local': ('sha256:fa851611730d1c888107b63fd0381283b02eaf7e7b9ab27972f3b2151061b060',
              '9010d5d28ea8a40fa41cba130c3b12efc49225c947d22907a47d869ddead447e'),
}


def save(path, data):
    with path.open('x', encoding='utf8') as stream:
        json.dump(data, stream, indent=2)
        stream.write('\n')


def replace_once(text, before, after):
    assert text.count(before) == 1, 'Reviewed helper changed; inspect before adapting'
    return text.replace(before, after)


def payloads():
    files = {name: (HERE / name).read_bytes() for name in ('release.py', 'runtime.py', 'content.py', 'capture.py')}
    files['item_stat_rounding.py'] = (ROOT / 'tools/item_stat_rounding.py').read_bytes()
    local = ROOT / 'docs/balance/classic-20261204/local'
    prior = ROOT / 'docs/releases/classic-qa-20261127/ops'
    reused = {'local_runtime.py': local / 'runtime.py', 'snapshot.py': local / 'snapshot.py',
              'preservation.py': local / 'preservation.py', 'boot_config.py': local / 'boot_config.py',
              'common.py': prior / 'release.py',
              'world_count.py': ROOT / 'docs/dungeons/readiness-20261106/deployment/world_count.py',
              'isolated.py': ROOT / 'docs/balance/classic-20261204/release/isolated.py'}
    for name, path in reused.items():
        files[name] = path.read_bytes()
    files['boot_config.py'] = files['boot_config.py'].replace(b'.classic-balance-', b'.item-stat-rounding-')
    fixture = files['isolated.py'].decode()
    fixture = replace_once(fixture, "LABEL='nightcap.classic-balance-fixture'", "LABEL='nightcap.item-stat-rounding-fixture'")
    fixture = replace_once(fixture, "'exec','-T','db','mariadb-dump','--defaults-extra-file=/run/secrets/db_backup_config'",
                           "'exec','-T',self.live_service,'mariadb-dump','--defaults-extra-file='+self.live_options")
    fixture = replace_once(fixture, "'mariadb','-uroot','--batch','--raw','-N'", "'mariadb','-uroot','--quick','--batch','--raw','-N'")
    fixture = replace_once(fixture, 'check=True,timeout=300)', 'check=True,timeout=900)')
    files['isolated.py'] = fixture.encode()
    patterns_path = prior / 'runtime_errors.py'
    tree = ast.parse(patterns_path.read_text())
    values = [node.value for node in tree.body if isinstance(node, ast.Assign)
              and any(isinstance(target, ast.Name) and target.id == 'PATTERNS' for target in node.targets)]
    assert len(values) == 1
    patterns = ast.literal_eval(values[0])
    assert set(patterns) == {'native', 'quest', 'database'}
    files['runtime-patterns.json'] = (json.dumps({'source_sha256': sha(patterns_path), 'patterns': patterns}, indent=2) + '\n').encode()
    files['reuse.json'] = (json.dumps({name: {'source': str(path.relative_to(ROOT)).replace('\\', '/'),
                                          'sha256': sha(path)} for name, path in reused.items()}, indent=2) + '\n').encode()
    return files


def write_files(destination, files):
    assert not destination.exists(), 'Fresh destination required'
    destination.mkdir(parents=True, mode=0o700)
    for name, raw in files.items():
        assert Path(name).name == name
        with (destination / name).open('xb') as stream:
            stream.write(raw)


def smoke(destination):
    code = """import sys,subprocess
sys.dont_write_bytecode=True
sys.path.insert(0,sys.argv[1])
def forbidden(*a,**k):raise AssertionError('Offline smoke attempted runtime IO')
subprocess.check_output=subprocess.run=subprocess.Popen=forbidden
import release,runtime,content,capture,local_runtime,boot_config,isolated,preservation
print('PASS offline packaged imports; external process transport disabled')
"""
    subprocess.run([sys.executable, '-I', '-c', code, str(destination.resolve())], check=True, cwd=destination)


def package(destination, capture_path, preimages_path, forward, rollback, layout_path, provenance_path,
            contract_path, contract_proof_path, source, archive):
    assert re.fullmatch('[0-9a-f]{40}', source)
    cap = read(capture_path)
    environment = cap['environment']
    image, zone = PINS[environment]
    baseline = cap['baseline']
    assert baseline['image'] == image and baseline['binaries']['zone'] == zone
    policy = Policy(preimages_path)
    assert policy.data['image'] == image and cap['preimages_sha256'] == sha(preimages_path)
    for path, reverse in ((forward, False), (rollback, True)):
        assert gzip.decompress(path.read_bytes()).decode() == generate(policy.data, reverse=reverse), 'Generated SQL differs from capture'
    layout, proof = read(layout_path), read(provenance_path)
    validate_layout(layout)
    assert proof['layout_sha256'] == sha(layout_path)
    assert proof['shared_memory_sha256'] == baseline['binaries']['shared_memory']
    assert proof['paired_zone_sha256'] == zone
    contract_proof = read(contract_proof_path)
    extracted = ROOT / 'docs/balance/classic-20261204/native' / environment / 'build.json'
    extraction = read(extracted)
    if 'runtime_contract_sha256' in contract_proof:
        assert contract_proof['runtime_contract_sha256'] == sha(contract_path)
        assert contract_proof['binaries']['zone'] == zone
    else:
        # The current Item Attunement link retained the compiled contract header;
        # authenticate its current build receipt and the original extraction.
        assert environment == 'production' and contract_proof['zone'] == zone and contract_proof['status'] == 'PASS'
        assert contract_proof['runtime_contract_header'] == extraction['compiled_contract_header_sha256']
        assert extraction['runtime_contract_sha256'] == sha(contract_path)
    normalized_contract = dict(binaries={'zone': zone}, runtime_contract_sha256=sha(contract_path),
                               current_build_receipt_sha256=sha(contract_proof_path), extraction_sha256=sha(extracted))
    assert set(read(contract_path)) == {'schema', 'content'}
    files = payloads()
    files.update({'preimages.json.gz': preimages_path.read_bytes(), 'forward.sql.gz': forward.read_bytes(),
                  'rollback.sql.gz': rollback.read_bytes(), 'runtime-contract.json': contract_path.read_bytes(),
                  'layout.json': layout_path.read_bytes(), 'layout-provenance.json': provenance_path.read_bytes(),
                  'contract-provenance.json': (json.dumps(normalized_contract, indent=2)+'\n').encode(),
                  'contract-build-receipt.json': contract_proof_path.read_bytes(), 'contract-extraction.json': extracted.read_bytes(),
                  'baseline-capture.json': capture_path.read_bytes()})
    manifest = dict(kind='item-data-only', environment=environment, source=source, baseline=baseline,
                    archive=archive, cache_bytes=cap['cache_bytes'], helpers=cap.get('helpers', {}),
                    layout=layout, layout_provenance=proof,
                    files={name: hashlib.sha256(raw).hexdigest() for name, raw in files.items()})
    write_files(destination, files)
    save(destination / 'manifest.json', manifest)
    smoke(destination)
    return dict(environment=environment, image=image, definitions=len(policy.ids), manifest_sha256=sha(destination / 'manifest.json'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest='action', required=True)
    support = commands.add_parser('support', help='Fresh read-only capture support package; no runtime calls')
    support.add_argument('--destination', type=Path, required=True)
    pack = commands.add_parser('package')
    for name in ('destination', 'capture', 'preimages', 'forward', 'rollback', 'layout', 'provenance', 'contract', 'contract-proof'):
        pack.add_argument('--' + name, type=Path, required=True)
    pack.add_argument('--source', required=True)
    pack.add_argument('--archive', required=True)
    args = parser.parse_args()
    if args.action == 'support':
        write_files(args.destination, payloads())
        smoke(args.destination)
    else:
        print(json.dumps(package(args.destination, args.capture, args.preimages, args.forward, args.rollback,
             args.layout, args.provenance, args.contract, args.contract_proof, args.source, args.archive)))
