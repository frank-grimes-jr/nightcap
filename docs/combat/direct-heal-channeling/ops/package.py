"""Offline immutable package creation; never contacts or changes a server."""
import argparse
import copy
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess

from binary_release import sha

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
HELPERS = ('data_runtime.py', 'paired_runtime.py', 'local_runtime.py', 'snapshot.py',
    'preservation.py', 'boot_config.py', 'common.py', 'world_count.py', 'isolated.py',
    'runtime-patterns.json', 'lantern_contract.py', 'world_start.py', 'public_float.py',
    'item_stat_rounding.py', 'baseline_content.py', 'content.py', 'correction_sql.py',
    'aa_catalog.py', 'native_world_probe.py', 'correction.json.gz', 'projection.json',
    'runtime-contract-after.json', 'lantern-after.json')


def read(path):
    return json.loads(path.read_bytes())


def helper_pin(name, manifest, envelope=None):
    expected = manifest['files'].get(name)
    if envelope is not None:
        assert envelope['manifest_sha256']
        expected = envelope['files'].get('install_local.py' if name == 'install_core.py' else name, expected)
    assert expected, 'Unauthenticated helper: '+name
    return expected


def verify_measurement(native_receipt, proof, baseline):
    measurement_path = native_receipt.parent/'measurement.json'
    measured = read(measurement_path)
    assert measured['status'] == 'PASS' and measured['target'] == proof['target']
    assert measured['candidate_receipt_sha256'] == sha(native_receipt)
    for field in ('baseline', 'zone', 'source_after', 'patch_sha256'):
        assert measured[field] == proof[field]
    assert measured['no_equipment'] is True and measured['attempts_per_mode'] == 100
    assert measured['class_spell_pairs']
    assert measured['spell_cache_sha256'] == baseline['cache']['spells']
    assert measured['item_cache_sha256'] == baseline['cache']['items']
    for kind in ('baseline', 'candidate'):
        assert measured['raw_results'][kind] == sha(native_receipt.parent/'measurement'/(kind+'.json'))
    return measurement_path


def seal(previous, predecessor_pin, capture, zone, source, archive, output, native_receipt):
    assert __debug__ and not output.exists()
    assert re.fullmatch('[0-9a-f]{40}', source)
    assert sha(previous/'manifest.json') == predecessor_pin
    old = read(previous/'manifest.json')
    current = read(capture)
    assert current['status'] == 'PASS' and current['predecessor_manifest'] == predecessor_pin
    assert current['environment'] == old['environment']
    assert current['predecessor_verified_sha256'] == sha(previous/'independent-verified.json')
    baseline = copy.deepcopy(current['current'])
    proof = read(native_receipt)
    assert proof['status'] == 'PASS' and proof['target'] == current['environment']
    assert proof['zone'] == sha(zone) and proof['baseline'] == baseline['binaries']['zone']
    assert proof['retained_inputs'] == 143 and len(proof['link_inputs']) == 144
    baseline_receipt = native_receipt.parent/'baseline.json'
    reproduced = read(baseline_receipt)
    assert reproduced['status'] == 'PASS' and reproduced['target'] == current['environment']
    assert reproduced['zone'] == proof['baseline'] and reproduced['attack_source'] == proof['source_before']
    old_inputs, new_inputs = reproduced['inputs'], proof['link_inputs']
    retained = set(old_inputs) & set(new_inputs)
    assert len(retained) == 143 and len(old_inputs) == len(new_inputs) == 144
    assert all(old_inputs[name] == new_inputs[name] for name in retained)
    assert len(set(old_inputs)-retained) == len(set(new_inputs)-retained) == 1
    assert Path(next(iter(set(old_inputs)-retained))).name in ('attack.o', 'attack.cpp.o')
    assert Path(next(iter(set(new_inputs)-retained))).name == 'attack.o'
    assert proof['dependencies'] == 'PASS' and proof['missing_config_smoke'] == 'PASS before any DB connection'
    assert proof['strip_proof']
    measurement_path = verify_measurement(native_receipt, proof, baseline)
    before = subprocess.check_output(['git', 'show', '8d63e14bd24650ae40e57011af263d163bcf8f17:server-mods/code/zone/attack.cpp'], cwd=ROOT).decode()
    after = subprocess.check_output(['git', 'show', source+':server-mods/code/zone/attack.cpp'], cwd=ROOT).decode()
    patch = ''.join(difflib.unified_diff(before.splitlines(True), after.splitlines(True), fromfile='a/zone/attack.cpp', tofile='b/zone/attack.cpp')).encode()
    assert patch and hashlib.sha256(patch).hexdigest() == proof['patch_sha256'], 'Native delta is not the committed feature'
    catalog = subprocess.check_output(['git', 'show', source+':server-mods/code/common/spell_class_catalog.h'], cwd=ROOT)
    assert hashlib.sha256(catalog.replace(b'\r\n', b'\n')).hexdigest() == proof['catalog_sha256']
    files = {name: previous/name for name in HELPERS}
    extras = {}
    if current['environment'] == 'production':
        files.update({name: previous/name for name in ('production_release.py', 'install_core.py', 'historical_guard.py', 'original-preimages.json.gz')})
    else:
        envelope = read(previous/'install-envelope.json')
        assert envelope['manifest_sha256'] == predecessor_pin
        for name, digest in envelope['files'].items():
            assert sha(previous/name) == digest
        assert sha(previous/'install_local.py') == envelope['files']['install_local.py']
        files['install_core.py'] = previous/'install_local.py'
        selector = Path(envelope['selector'])
        assert sha(selector) == baseline['publication'].pop(str(selector))
        extras['selector-before.yml'] = selector.read_bytes()
    for name, path in files.items():
        expected = helper_pin(name, old, envelope if current['environment'] == 'local' else None)
        assert sha(path) == expected, name
    sources = {}
    for name in ('binary_release.py', 'release_operator.py', 'package.py'):
        path = HERE/name
        relative = path.relative_to(ROOT).as_posix()
        blob = subprocess.check_output(['git', 'show', source+':'+relative], cwd=ROOT)
        assert blob.replace(b'\r\n', b'\n') == path.read_bytes().replace(b'\r\n', b'\n'), 'Commit release operators before sealing'
        sources[relative] = sha(path)
        files[name] = path
    native_binding = {}
    for relative in ('server-mods/code/zone/attack.cpp', 'tools/tests/fixtures/direct_heal_channeling.cpp', 'tools/tests/test_direct_heal_channeling.py'):
        path = ROOT/relative
        blob = subprocess.check_output(['git', 'show', source+':'+relative], cwd=ROOT)
        assert blob.replace(b'\r\n', b'\n') == path.read_bytes().replace(b'\r\n', b'\n'), 'Uncommitted gameplay source'
        native_binding[relative] = hashlib.sha256(blob).hexdigest()
    files.update({'zone': zone, 'capture.json': capture, 'native-candidate.json': native_receipt,
                  'native-baseline.json': baseline_receipt, 'native-measurement.json': measurement_path,
                  'measurement-baseline.json': native_receipt.parent/'measurement/baseline.json',
                  'measurement-candidate.json': native_receipt.parent/'measurement/candidate.json'})
    output.mkdir(parents=True)
    for name, path in files.items():
        with (output/name).open('xb') as stream:
            stream.write(path.read_bytes())
    for name, raw in extras.items():
        with (output/name).open('xb') as stream:
            stream.write(raw)
    manifest = dict(kind='direct-heal-binary-only-v1', environment=current['environment'], source=source,
        archive=str(archive).replace('\\', '/'), baseline=baseline, baseline_image_ref=baseline['image_ref'],
        binaries={'zone': sha(zone)}, aa_catalog=current['aa_catalog'], helpers=old.get('helpers', {}),
        predecessor_manifest=predecessor_pin, sources=sources, native_binding=native_binding,
        files={p.name: sha(p) for p in output.iterdir()})
    if current['environment'] == 'local':
        manifest['image_selector'] = dict(publication_key=str(selector), before_sha256=sha(selector))
    with (output/'manifest.json').open('x') as stream:
        json.dump(manifest, stream, indent=2)
    return sha(output/'manifest.json')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ('previous', 'capture', 'zone', 'archive', 'output', 'native-receipt'):
        p.add_argument('--'+name, type=Path, required=True)
    for name in ('predecessor-pin', 'source'):
        p.add_argument('--'+name, required=True)
    a = p.parse_args()
    print(seal(a.previous, a.predecessor_pin, a.capture, a.zone, a.source, a.archive, a.output, a.native_receipt))
