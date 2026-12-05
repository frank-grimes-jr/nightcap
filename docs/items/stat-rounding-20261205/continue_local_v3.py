"""One-shot completion of the exact pre-image-selection LocalDev v3 hold.

No migration, image rebuild, player restore, or immutable-package edit. Import is
offline; only explicit --execute reaches the retained lifecycle. Never replay.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAGE = ROOT / 'artifacts/stat-rounding-20261205/release-local-v3'
CANDIDATE = 'sha256:1b7eb643fc8a02c180c0149e1dbc6b96b65e20a9f6dae10645d044f8c3172db2'
PINS = {
    'manifest.json': '1513e7b416df2fe873cc08cad9ad4f4065340f72a5c4f719a07a3f719bc3f9d6',
    'prepared.json': 'fcae34638f8ae0008c977e71bbe30aafe2d895bc6276f4801940ed91bf77d571',
    'held.json': '1978c68301373455e0e3665944b155b89ee35450d04a849fc7a4612325d6457a',
    'sql-applied.json': '3fb43469661db6e00d4c2e881fdd352501ddadeb2b46c0469ada3b16145aef17',
    'sql-started.json': '4a1156427e518449da95e3f882a315725978a6d0b30d772833c339311c42aa9b',
    'activation-started.json': '506bef1a578e374421f84ad0d77846d30082a2d21806a318f18e5f2f3c4e9899',
    'stopped.json': 'c9e9120fca3aa76b3f827253223ba05c67ea8afedaa28e6e1cd656de8a2aa57b',
    'admission-drained.json': 'cdfe6f08dc1be9568c3c8eadae900d6b0d28a71b2a8e8f5fc45c0db07806deaf',
    'locked-boot.json': 'ad4547f6d42bf96f47a1f2b38f81ff5ad01d7a1a05c86487a00843db4b95a24b',
    'backup.json': 'a7211c7bb45fac6327a09cc926bcc2634f8c48252978e43db27827ccbc883eaf',
    'image-built.json': '8bfea609bca84e0b67a91e394cb4b6fc945f2c183e4e9a977ab5d8aea53eee77',
    'rehearsal.json': '09f02c2cbcb17b442246003d7e016c943ad1dfda62ea777ded585f16f76fc334',
    'expected-boot-state.json': 'a27947ba99c4513cc3ccd35f94dab00c0b24488c31e6a281a5d3cc6c52339be6',
    'native-expiry.json': '60f6ac29f671b4988489e0961804def9d474e7dae73b9eb2c35c0b3077e28b6e',
}
ABSENT = ('image-selected.json', 'startup-ready.json', 'market-world-start.json',
          'boot-config-restored.json', 'verified-closed.json', 'opening.json',
          'deployed.json', 'recovery-started.json', 'continuation-started.json',
          'continuation-terminal.json', 'continuation-backup.json',
          'continuation-stopped.json', 'continuation-native-expiry.json',
          'continuation-expected-boot-state.json')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def authenticated_package(stage):
    """Authenticate every import before executing package code."""
    assert __debug__ and stage.is_dir() and not stage.is_symlink()
    for name, pin in PINS.items():
        path = stage / name
        assert path.is_file() and not path.is_symlink() and sha(path) == pin, name
    m, prepared = read(stage/'manifest.json'), read(stage/'prepared.json')
    assert m['kind'] == 'item-zone-pair' and m['environment'] == 'local'
    assert prepared['manifest'] == PINS['manifest.json'] and prepared['image'] == CANDIDATE
    assert read(stage/'held.json') == {'stop_attempted': True, 'opening_attempted': False}
    for name, pin in m['files'].items():
        path = stage/name
        assert Path(name).name == name and path.is_file() and not path.is_symlink() and sha(path) == pin, name
    assert read(stage/'rehearsal.json') == prepared['rehearsal']
    assert prepared['rehearsal']['image'] == CANDIDATE
    assert prepared['rehearsal']['native_contract'] == {'status':'PASS','dungeon':441,'lantern':128,'item_size':1332}
    assert read(stage/'sql-started.json')['sha256'] == m['files']['forward.sql.gz']
    assert read(stage/'sql-applied.json')['definitions'] == prepared['items']['changed']
    assert read(stage/'activation-started.json') == dict(image=CANDIDATE, baseline=m['baseline']['image'], source=m['source'])
    assert read(stage/'image-built.json') == dict(image=CANDIDATE, binaries=dict(m['baseline']['binaries'], **m['binaries']))
    return m, prepared


def package_gate(stage):
    result = authenticated_package(stage)
    assert not any((stage / name).exists() for name in ABSENT), 'Continuation/recovery/boot already attempted'
    return result


def game_pointer(original, oldref, newref):
    """Reject ambiguous YAML; replace the one exact eqemu-server image value."""
    assert re.fullmatch(r'sha256:[0-9a-f]{64}', newref)
    lines = original.splitlines(keepends=True)
    headers = [i for i, line in enumerate(lines) if line.rstrip(b'\r\n') == b'  eqemu-server:']
    assert len(headers) == 1, 'Expected one exact eqemu-server service'
    start = headers[0] + 1
    end = next((i for i in range(start, len(lines))
                if re.match(rb'^(?:[^ #\r\n]|  [^ #\r\n])', lines[i])), len(lines))
    candidates = [i for i in range(start, end) if lines[i].startswith(b'    image:')]
    assert len(candidates) == 1, 'Expected one game image'
    index = candidates[0]
    expected = b'    image: ' + oldref.encode()
    assert lines[index].rstrip(b'\r\n') == expected, 'Game image preimage drift'
    # Retained atomic_pointer substitutes globally. Prove its exact matcher can
    # only touch this service before calling it; all other bytes remain pinned.
    assert sum(line.rstrip(b'\r\n') == expected for line in lines) == 1
    lines[index] = b'    image: ' + newref.encode() + lines[index][len(expected):]
    return b''.join(lines)


def select_game(rt, prepared):
    rt.assert_stopped()
    pointer = rt.rt.ops.PTR
    assert pointer == Path(rt.m['image_selector']['publication_key'])
    assert pointer.is_file() and not pointer.is_symlink()
    original = pointer.read_bytes()
    assert hashlib.sha256(original).hexdigest() == rt.m['image_selector']['before_sha256']
    expected = game_pointer(original, rt.m['baseline_image_ref'], prepared['image'])
    rt.rt.ops.atomic_pointer(rt.m['baseline_image_ref'], prepared['image'])
    assert pointer.read_bytes() == expected, 'Image selector altered unrelated bytes'
    rt.save('image-selected.json', dict(image=prepared['image'],
        before_sha256=hashlib.sha256(original).hexdigest(), after_sha256=hashlib.sha256(expected).hexdigest()))
    rt.selected_image = prepared['image']


def stopped_gate(rt, prepared, lock):
    rt.assert_stopped()
    current = rt.state()
    state = current['State']
    assert current['Image'] == prepared['baseline']['image']
    assert current['Config']['Image'] == rt.m['baseline_image_ref']
    assert state['StartedAt'] == prepared['baseline']['started']
    assert state['ExitCode'] == 0 and state['Pid'] == 0
    assert current['RestartCount'] == prepared['baseline'].get('restarts', 0)
    rt.ensure_locked_boot(lock)
    assert rt.rt.services() == prepared['baseline']['services']
    publication = rt.local_publication()
    assert publication.pop(rt.m['image_selector']['publication_key']) == rt.m['image_selector']['before_sha256']
    assert publication == prepared['baseline']['publication']
    assert rt.rules() == prepared['baseline']['rules']
    # Exact stopped files, read through the retained no-network volume helper.
    code = """import hashlib,json
from pathlib import Path
b=Path('/srv/nightcap');n=Path('/opt/nightcap/bin')
def h(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
print(json.dumps(dict(binaries={k:h(n/k) for k in ('world','zone','shared_memory','ucs','loginserver')},runtime={p.relative_to(b).as_posix():h(p) for d in ('quests','plugins','lua_modules') for p in (b/d).rglob('*') if p.is_file() and p.suffix in ('.lua','.pl','.json')},cache={k:h(b/'shared'/k) for k in ('items','spells')},config_sha256=h(b/'eqemu_config.json'))))
"""
    files = json.loads(rt.rt.volume_command(code))
    for key in ('binaries','runtime','cache'):
        assert files[key] == prepared['baseline'][key], 'Stopped file drift: '+key
    assert files['config_sha256'] == lock['locked']
    assert rt.state()['State'] == state, 'Stopped generation changed'
    return dict(container=current['Id'], started=state['StartedAt'], files=files)


def continue_release(rt, policy, release, prepared, m, stopped=stopped_gate, selector=select_game):
    """The post-SQL half of retained activate, with exclusive fresh evidence."""
    stage, save = rt.stage, rt.save
    rt.check_locks()
    rt.storage()
    lock = read(stage/'locked-boot.json')
    stopped(rt, prepared, lock)
    assert policy.verify(rt.sql, 'after') == prepared['items'], 'Full after/outside item drift'
    rt.contract('after')
    saved, market = rt.saved(), rt.market()
    # The original stopped backup remains valid; make a new complete backup of
    # current state as well, without restoring either snapshot.
    save('continuation-started.json', dict(manifest=PINS['manifest.json'], prepared=PINS['prepared.json'],
        held=PINS['held.json'], image=prepared['image'], helper_sha256=sha(Path(__file__)), mode='post-sql-only'))
    opening = False
    try:
        backup = rt.backup()
        assert backup['gzip_integrity'] and sha(Path(backup['path'])) == backup['sha256']
        save('continuation-backup.json', backup)
        assert rt.saved() == saved and rt.market() == market
        evidence = stopped(rt, prepared, lock)
        save('continuation-stopped.json', dict(**evidence, saved=saved, market=market))
        expected = rt.boot_state(saved, prefix='continuation-')
        selector(rt, prepared)
        rt.start()
        current = release.verify(rt, policy, 'after', prepared, closed=True)
        assert rt.saved() == expected
        rotation = rt.verify_market(market, current['started'])
        rt.restore_boot(lock)
        save('boot-config-restored.json', {'sha256': prepared['baseline']['config_sha256']})
        rt.assert_closed()
        rt.assert_config(prepared['baseline'])
        assert rt.saved() == expected
        save('verified-closed.json', dict(started=current['started'], market=rotation))
        save('opening.json', {'image': prepared['image']})
        opening = True
        rt.open_admission()
        final = release.verify(rt, policy, 'after', prepared)
        assert final['started'] == current['started']
        rt.assert_open()
        save('deployed.json', dict(image=prepared['image'], source=m['source'],
            backup=backup['sha256'], definitions=len(policy.ids), player_qa='open'))
        save('continuation-terminal.json', dict(status='PASS', resolves_held_sha256=PINS['held.json'],
            deployed_sha256=sha(stage/'deployed.json'), opening_attempted=True,
            intent_sha256=sha(stage/'continuation-started.json')))
    except BaseException:
        held = False
        try:
            rt.hold(not opening)
            held = True
        finally:
            save('continuation-terminal.json', dict(status='FAILED', hold_completed=held,
                opening_attempted=opening, original_held_sha256=PINS['held.json'], replay_permitted=False,
                intent_sha256=sha(stage/'continuation-started.json')))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute', action='store_true', help='Run reviewed one-shot LocalDev continuation')
    args = parser.parse_args()
    m, prepared = package_gate(STAGE)
    if not args.execute:
        print(json.dumps(dict(status='OFFLINE_PACKAGE_PASS', manifest=PINS['manifest.json'], candidate=CANDIDATE)))
        return
    assert os.name == 'nt'
    # A new process prevents a checkout module shadowing authenticated imports.
    assert not any(name in sys.modules for name in ('content','paired_runtime','data_runtime','preservation','local_runtime'))
    sys.path.insert(0, str(STAGE))
    spec = importlib.util.spec_from_file_location('continued_paired_release', STAGE/'release.py')
    release = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(release)
    assert release.manifest() == m
    from content import Policy, cache_check
    from paired_runtime import Runtime
    policy = Policy(STAGE/'preimages.json.gz')
    work = Path(prepared['rehearsal']['work'])
    assert work.resolve() == (Path(m['archive'])/('rehearsal-'+STAGE.name)).resolve()
    assert sha(work/'old-items') == prepared['baseline']['cache']['items']
    assert cache_check(work/'old-items', work/'shared/items', m['layout'], policy) == {
        key:prepared['rehearsal'][key] for key in ('records','changed','unchanged','items_sha256')}
    original_backup = read(STAGE/'backup.json')
    assert sha(Path(original_backup['path'])) == original_backup['sha256']
    rt = Runtime(STAGE, m, release.save)
    with rt.locks():
        package_gate(STAGE)
        continue_release(rt, policy, release, prepared, m)


if __name__ == '__main__':
    main()
