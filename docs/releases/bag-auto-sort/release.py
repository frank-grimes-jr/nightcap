"""Activate the tested bag sorting zone with a stopped backup and reversible image switch."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import time

import common as ops

STAGE = ops.STAGE
RELEASE = 'bag-auto-sort-20261130'
TAG = ('nightcap-local' if ops.LOCAL else 'nightcap-game') + ':' + RELEASE
TIERS = ('Zone:LootTierEpicChance', 'Zone:LootTierLegendaryChance', 'Zone:LootTierRareChance')
FILTER = 'rule_name IN (' + ','.join("'" + name + "'" for name in TIERS) + ')'
SELECT = 'SELECT ruleset_id,rule_name,rule_value FROM rule_values WHERE ' + FILTER + ' ORDER BY rule_name,ruleset_id;'


def rows(value):
    return [f'1\t{name}\t{n}' for name, n in zip(TIERS, (500, value, 2000))]


def read(name):
    return json.loads((STAGE / name).read_bytes())


def manifest():
    data = read('manifest.json')
    assert re.fullmatch('[0-9a-f]{40}', data['source'])
    assert set(data['operator']) == {'release.py', 'common.py', 'world_count.py', 'probe.py'}
    for name, pin in data['operator'].items():
        assert ops.digest(STAGE / name) == pin
    assert ops.digest(STAGE / 'zone') == data['zone'] != data['binaries']['zone']
    return data


def check(m, candidate):
    expected_image = read('prepared.json')['image'] if candidate else m['base_image']
    game = ops.state(ops.SERVICE)
    assert game['Image'] == expected_image and game['State']['Health']['Status'] == 'healthy'
    assert not game['State']['OOMKilled']
    if candidate:
        assert game['RestartCount'] == 0
    snapshot = json.loads(ops.compose('exec', '-T', ops.SERVICE, 'python3', '-', data=(STAGE/'probe.py').read_bytes()))
    snapshot['quests'] = {name: hashlib.sha256(base64.b64decode(value)).hexdigest() for name, value in snapshot['quests'].items()}
    expected = dict(m['binaries'], zone=m['zone']) if candidate else m['binaries']
    assert snapshot['binaries'] == expected and snapshot['cache'] == m['cache'] and snapshot['quests'] == m['quests']
    actual = ops.db(SELECT).splitlines()
    assert actual == rows(700)
    assert ops.db("SELECT ENGINE FROM information_schema.TABLES WHERE TABLE_SCHEMA='peq' AND TABLE_NAME='inventory'") == 'InnoDB'
    setting=ops.db("SELECT access FROM command_settings WHERE command='sortbags'")
    assert setting in ('', '0'), 'Existing command override denies ordinary access'
    return dict(image=expected_image, source=m['source'], players=ops.world('GetPlayerCount'), rules=actual, **snapshot)


def prepare(m):
    check(m, False)
    volume = STAGE if ops.LOCAL else Path('/mnt/archive')
    size = int(ops.db("SELECT SUM(data_length) FROM information_schema.tables WHERE table_schema='peq'"))
    assert shutil.disk_usage(volume).free > size + 512*1024**2
    image = m['base_image']
    assert ops.run('docker', 'image', 'inspect', '--format', '{{.Id}}', m['base_tag']).decode().strip() == image
    base = TAG + '-base-' + image[7:19]
    ops.run('docker', 'tag', image, base)
    context = STAGE / 'image'
    context.mkdir(exist_ok=True)
    (context/'Dockerfile').write_text(f'FROM {base}\nCOPY --chmod=0755 zone /opt/nightcap/bin/zone\n')
    if not (context/'zone').exists():
        shutil.copyfile(STAGE/'zone', context/'zone')
    assert ops.digest(context/'zone') == m['zone']
    ops.run('docker', 'build', '--network', 'none', '--pull=false', '-t', TAG, context)
    candidate = ops.run('docker', 'image', 'inspect', '--format', '{{.Id}}', TAG).decode().strip()
    assert ops.run('docker', 'run', '--rm', '--network', 'none', '--entrypoint', 'sha256sum', candidate,
                   '/opt/nightcap/bin/zone').split()[0].decode() == m['zone']
    assert b'not found' not in ops.run('docker', 'run', '--rm', '--network', 'none', '--entrypoint', 'ldd', candidate, '/opt/nightcap/bin/zone')
    receipt = dict(manifest=ops.digest(STAGE/'manifest.json'), image=candidate)
    if (STAGE/'prepared.json').exists():
        assert read('prepared.json') == receipt
    else:
        ops.evidence('prepared.json', receipt)


def activate(m, forward):
    prepared = read('prepared.json')
    assert prepared['manifest'] == ops.digest(STAGE/'manifest.json')
    assert ops.run('docker', 'image', 'inspect', '--format', '{{.Id}}', TAG).decode().strip() == prepared['image']
    selector = TAG if ops.LOCAL else prepared['image']
    old, new = (m['base_tag'], selector) if forward else (selector, m['base_tag'])
    assert check(m, not forward)['players'] == 0, 'Game occupied'
    assert ops.db("SELECT IS_FREE_LOCK('nightcap_gm_writes')") == '1'
    assert ops.LOCAL or not (ops.ROOT/'private/gm-maintenance.json').exists()
    assert not ops.world('IsLocked') and (ops.LOCAL or ops.state('gateway')['State']['Running'])
    phase = 'activation' if forward else 'rollback'
    ops.evidence(phase+'-started.json', dict(source=m['source']))
    stopped = switched = opening = False
    try:
        if ops.LOCAL:
            assert ops.world('Lock')['status'] == 'complete' and ops.world('IsLocked')
        else:
            ops.compose('stop', 'gateway')
            assert not ops.state('gateway')['State']['Running']
            time.sleep(125)
        assert ops.world('GetPlayerCount') == 0
        ops.stop_game()
        stopped = True
        ops.evidence(phase+'-backup.json', ops.backup())
        ops.atomic_pointer(old, new)
        switched = True
        ops.start_game()
        result = check(m, forward)
        assert result['players'] == 0
        ops.evidence(phase+'-verified.json', result)
        opening = True
        ops.reopen()
        assert not ops.world('IsLocked')
        ops.evidence(phase+'-complete.json', dict(result, admission_open=True))
    except BaseException:
        if opening:
            raise
        if stopped:
            if ops.state(ops.SERVICE)['State']['Running']:
                assert ops.world('GetPlayerCount') == 0
                ops.stop_game()
            if switched:
                ops.atomic_pointer(new, old)
        ops.start_game()
        check(m, not forward)
        ops.reopen()
        raise


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Integrity checks disabled')
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('prepare', 'activate', 'rollback', 'verify', 'preflight'))
    action = parser.parse_args().action
    with ops.locks():
        data = manifest()
        if action == 'prepare':
            prepare(data)
        elif action == 'verify':
            print(json.dumps(check(data, True)))
        elif action == 'preflight':
            print(json.dumps(check(data, False)))
        else:
            activate(data, action == 'activate')
