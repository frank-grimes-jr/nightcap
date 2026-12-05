"""Paired zone/item release. Explicit before/after contracts; no client publication."""
import argparse
import json
import os
import re
from pathlib import Path

from content import Policy, read, sha, validate_layout

STAGE = Path(__file__).resolve().parent


def save(name, data):
    with (STAGE / name).open('x', encoding='utf8') as stream:
        json.dump(data, stream, indent=2)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())
    if os.name == 'posix':
        directory = os.open(STAGE, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)


def manifest():
    assert __debug__
    value = read(STAGE / 'manifest.json')
    assert value['kind'] == 'item-zone-pair' and value['environment'] in ('local','production')
    assert re.fullmatch('[0-9a-f]{40}',value['source'])
    for name,pin in value['files'].items():
        path=STAGE/name
        assert Path(name).name==name and path.is_file() and not path.is_symlink() and sha(path)==pin,name
    assert value['binaries']=={'zone':value['files']['zone']}
    proof=read(STAGE/'candidate-build.json')
    assert proof['baseline']['zone']==value['baseline']['binaries']['zone']
    assert proof['binaries']==value['binaries']
    assert proof['runtime_contract_sha256']==value['files']['runtime-contract-after.json']
    assert proof['cache_validator_sha256']==value['files']['cache-validator']
    assert proof['last_lantern_catalog_sha256']==value['files']['lantern-after.json']
    assert proof['before_runtime_contract_sha256']==value['files']['runtime-contract-before.json']
    assert proof['before_last_lantern_catalog_sha256']==value['files']['lantern-before.json']
    assert proof['shared_memory_sha256']==value['baseline']['binaries']['shared_memory']
    validate_layout(value['layout'])
    assert read(STAGE/'layout.json')==value['layout']
    assert read(STAGE/'layout-provenance.json')['header_sha256']==proof['item_data_header_sha256']
    assert read(STAGE/'layout-provenance.json')['shared_memory_sha256']==proof['shared_memory_sha256']
    capture=read(STAGE/'baseline-capture.json')
    baseline=json.loads(json.dumps(capture['baseline']))
    assert capture['environment']==value['environment']
    assert capture['preimages_sha256']==value['files']['preimages.json.gz']
    if value['environment']=='local':
        selector=value['image_selector']
        assert baseline['publication'].pop(selector['publication_key'])==selector['before_sha256']
    assert baseline==value['baseline']
    from contract_pair import validate
    from lantern_contract import validate_pair
    policy=Policy(STAGE/'preimages.json.gz')
    validate(read(STAGE/'runtime-contract-before.json'),read(STAGE/'runtime-contract-after.json'),policy)
    validate_pair(read(STAGE/'lantern-before.json'),read(STAGE/'lantern-after.json'))
    return value


def verify(rt, policy, state, prepared, closed=False):
    current = rt.snapshot()
    expected = dict(prepared['baseline'])
    expected['cache'] = dict(expected['cache'])
    if state == 'after':
        expected['cache']['items'] = prepared['rehearsal']['items_sha256']
        expected['image'] = prepared['image']
        expected['binaries'] = dict(expected['binaries'], **rt.m['binaries'])
    if state == 'after' or closed:
        expected['restarts'] = 0
    rt.compare(current, expected)
    assert policy.verify(rt.sql, state) == prepared['items'], 'Outside item definitions changed'
    rt.contract(state)
    if closed:
        rt.assert_closed()
    current = rt.stable()
    rt.compare(current, expected)
    rt.check_config(expected, closed)
    return current


def prepare(rt, policy, m):
    assert not (STAGE / 'prepared.json').exists() and not (STAGE / 'activation-started.json').exists()
    rt.check_locks()
    rt.storage()
    baseline = rt.snapshot()
    rt.compare(baseline, m['baseline'])
    rt.check_config(m['baseline'], False)
    items = policy.verify(rt.sql, 'before')
    rt.contract('before')
    image = rt.image()
    rehearsal = rt.rehearsal(policy)
    assert policy.verify(rt.sql, 'before') == items
    after = rt.snapshot()
    rt.compare(after, baseline)
    assert after['config_sha256'] == baseline['config_sha256']
    assert after['started'] == baseline['started'] and after['workers'] == baseline['workers']
    result = dict(manifest=sha(STAGE / 'manifest.json'), image=image,
                  baseline=baseline, items=items, rehearsal=rehearsal, storage=rt.storage())
    save('prepared.json', result)
    return result


def activate(rt, policy, m):
    prepared = read(STAGE / 'prepared.json')
    assert prepared['manifest'] == sha(STAGE / 'manifest.json')
    assert not (STAGE / 'activation-started.json').exists(), 'Never replay activation'
    rt.check_locks()
    rt.storage()
    rt.assert_open_zero()
    current = verify(rt, policy, 'before', prepared)
    assert current['started'] == prepared['baseline']['started'] and current['workers'] == prepared['baseline']['workers']
    rt.assert_open_zero()
    save('activation-started.json', dict(image=prepared['image'], baseline=m['baseline']['image'], source=m['source']))
    stopping = opening = False
    try:
        rt.close_admission()
        rt.assert_closed()
        rt.assert_generation(prepared['baseline'])
        save('admission-drained.json', {'zero_players': True})
        stopping = True
        rt.stop()
        save('stopped.json', {'clean': True})
        saved, market = rt.saved(), rt.market()
        backup = rt.backup()
        assert backup['gzip_integrity'] and sha(Path(backup['path'])) == backup['sha256']
        save('backup.json', backup)
        rt.storage()
        assert rt.saved() == saved
        lock = rt.lock_boot(prepared['baseline'])
        save('locked-boot.json', lock)
        assert policy.verify(rt.sql, 'before') == prepared['items']
        save('sql-started.json', {'sha256': m['files']['forward.sql.gz']})
        elapsed = rt.apply('forward')
        assert policy.verify(rt.sql, 'after') == prepared['items'] and rt.saved() == saved
        save('sql-applied.json', {'seconds': elapsed, 'definitions': len(policy.ids)})
        # Compute expiry just before boot; a large migration can take longer than
        # the 600-second boundary exclusion window used by the old operator.
        expected = rt.boot_state(saved)
        rt.select(prepared['image'])
        rt.start()
        current = verify(rt, policy, 'after', prepared, closed=True)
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
        final = verify(rt, policy, 'after', prepared)
        assert final['started'] == current['started']
        rt.assert_open()
        save('deployed.json', dict(image=prepared['image'], source=m['source'],
             backup=backup['sha256'], definitions=len(policy.ids), player_qa='open'))
    except BaseException:
        try:
            rt.hold(stopping and not opening)
        finally:
            save('held.json', dict(stop_attempted=stopping, opening_attempted=opening))
        raise


def recover(rt, policy, m):
    """Before-opening inverse only. Preserve current players and leave closed."""
    assert (STAGE / 'stopped.json').exists() and not (STAGE / 'opening.json').exists()
    assert not (STAGE / 'recovery-started.json').exists() and not (STAGE / 'deployed.json').exists()
    prepared = read(STAGE / 'prepared.json')
    assert prepared['manifest'] == sha(STAGE / 'manifest.json')
    rt.assert_stopped()
    rt.check_locks()
    save('recovery-started.json', {'mode': 'before-opening-only'})
    try:
        saved, market = rt.saved(), rt.market()
        backup = rt.backup()
        assert backup['gzip_integrity'] and sha(Path(backup['path'])) == backup['sha256']
        save('recovery-backup.json', backup)
        assert policy.verify(rt.sql, 'either') == prepared['items']
        rt.apply('rollback')
        assert policy.verify(rt.sql, 'before') == prepared['items'] and rt.saved() == saved
        lock = read(STAGE / 'locked-boot.json') if (STAGE / 'locked-boot.json').exists() else None
        save('recovery-locked-boot.json', rt.recovery_lock(lock, prepared['baseline']))
        expected = rt.boot_state(saved, prefix='recovery-')
        rt.select(m['baseline']['image'])
        rt.start()
        current = verify(rt, policy, 'before', prepared, closed=True)
        assert rt.saved() == expected
        rotation = rt.verify_market(market, current['started'])
        save('recovery-verified-closed.json', dict(image=m['baseline']['image'], market=rotation))
    except BaseException:
        rt.hold(True)
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('prepare', 'activate', 'recover', 'verify'))
    args = parser.parse_args()
    m = manifest()
    from paired_runtime import Runtime
    rt = Runtime(STAGE, m, save)
    policy = Policy(STAGE / 'preimages.json.gz')
    with rt.locks():
        if args.action == 'prepare':
            print(json.dumps(prepare(rt, policy, m)))
        elif args.action == 'activate':
            activate(rt, policy, m)
        elif args.action == 'recover':
            recover(rt, policy, m)
        else:
            deployed = read(STAGE / 'deployed.json')
            current = verify(rt, policy, 'after', read(STAGE / 'prepared.json'))
            assert current['started'] == read(STAGE / 'verified-closed.json')['started']
            rt.assert_config(read(STAGE / 'prepared.json')['baseline'])
            rt.assert_open()
            print(json.dumps(deployed))
