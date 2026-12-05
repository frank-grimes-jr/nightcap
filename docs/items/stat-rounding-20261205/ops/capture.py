"""Explicit read-only environment baseline and public-item preimage capture.

Run from a fresh `package.py support` directory on the intended Docker host.
Nothing imports or runs the older release's activation command.
"""
import argparse
import datetime
import gzip
import hashlib
import json
import re
import types
from pathlib import Path

import item_stat_rounding as policy
from content import sha
from runtime import Runtime, OLD, module

HERE = Path(__file__).resolve().parent
PINS = {
    'production': ('sha256:906dbf290c41d3b333dac82680ea1127728cf725f9ac50ec97a4e9fe8d119460',
                   '17ee7fc27f42381aac901fb4d8c34ae390c795d1527d9b1a6dd807f0e2fcc21a'),
    'local': ('sha256:fa851611730d1c888107b63fd0381283b02eaf7e7b9ab27972f3b2151061b060',
              '9010d5d28ea8a40fa41cba130c3b12efc49225c947d22907a47d869ddead447e'),
}


def public_preimages(sql, image):
    columns = sorted(line.split('\t')[0] for line in sql('SHOW COLUMNS FROM items;').splitlines())
    assert all(re.fullmatch('[A-Za-z_][A-Za-z0-9_]*', c) for c in columns)
    expressions = {field: policy.expression(field) for field in sorted(policy.FIELDS)}

    def fingerprint(after):
        parts = ["IFNULL(HEX(CAST(" + (expressions[c] if after and c in expressions else '`' + c + '`')
                 + " AS CHAR CHARACTER SET utf8mb4)),'NULL')" for c in columns]
        return "SHA2(CONCAT_WS('|'," + ','.join(parts) + '),256)'

    fields = ['id', 'Name', 'itemclass', 'slots', 'augtype'] + sorted(expressions)
    pairs = ','.join(repr(field) + ',`' + field + '`' for field in fields)
    pairs += ",'before_hash',CONVERT(" + fingerprint(False) + " USING utf8mb4),'after_hash',CONVERT(" + fingerprint(True) + ' USING utf8mb4)'
    where = ('id BETWEEN 1 AND 1048575 AND itemclass=0 AND (slots>0 OR augtype>0) AND ('
             + ' OR '.join('`' + field + '`<>(' + expression + ')' for field, expression in expressions.items()) + ')')
    rows = [json.loads(line) for line in sql('SET NAMES utf8mb4; SET SESSION max_session_mem_used=134217728; '
            'SELECT JSON_OBJECT(' + pairs + ') FROM items WHERE ' + where + ' ORDER BY id;').splitlines()]
    return dict(captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), columns=columns, items=rows, image=image)


def capture(environment, output, item_output, expected_restarts=0):
    assert not output.exists() and not item_output.exists(), 'Fresh capture paths required'
    image, zone = PINS[environment]
    helpers = {}
    if environment == 'local':
        local = module('local_capture_runtime', HERE / 'local_runtime.py')
        local.initialize(HERE, lambda *_: (_ for _ in ()).throw(AssertionError('Capture attempted evidence mutation')))
        current = local.state()
        first = local.snapshot()
        binaries = first['binaries']
        cache_bytes = int(local.compose('exec', '-T', local.SERVICE, 'stat', '-c', '%s', '/srv/nightcap/shared/items'))
    else:
        old = module('production_capture', OLD)
        old.initialize()
        pending, seen = [old], set()
        while pending:
            value = pending.pop()
            if id(value) in seen:
                continue
            seen.add(id(value))
            name = getattr(value, '__file__', '') or ''
            if not name.startswith('/opt/nightcap/releases/'):
                continue
            helpers[name] = sha(Path(name))
            pending.extend(v for v in vars(value).values() if isinstance(v, types.ModuleType))
        current = old.r.state('game')
        binaries = {key[4:]: value for key, value in old.r.image_hashes(image).items() if key.startswith('bin/')}
        cache_bytes = (old.ROOT / 'data/server/shared/items').stat().st_size
    assert type(expected_restarts) is int and expected_restarts >= 0
    assert current['Image'] == image and binaries['zone'] == zone
    assert current['RestartCount'] == expected_restarts, 'Unexpected baseline restart counter'
    m = dict(environment=environment, archive=str(HERE), baseline=dict(image=image, binaries=binaries), helpers=helpers)
    rt = Runtime(HERE, m, lambda *_: (_ for _ in ()).throw(AssertionError('Capture attempted evidence mutation')))
    baseline = rt.snapshot()
    assert baseline['restarts'] == expected_restarts
    items = public_preimages(rt.sql, image)
    after = rt.snapshot()
    rt.compare(after, baseline)
    assert after['started'] == baseline['started'] and after['workers'] == baseline['workers']
    raw = gzip.compress(json.dumps(items, separators=(',', ':')).encode(), mtime=0)
    with item_output.open('xb') as stream:
        stream.write(raw)
    value = dict(environment=environment, baseline=baseline, helpers=helpers, cache_bytes=cache_bytes,
                 captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), preimages_sha256=hashlib.sha256(raw).hexdigest(),
                 expected_historical_restarts=expected_restarts, capture_source_sha256=sha(HERE / 'capture.py'),
                 runtime_source_sha256=sha(HERE / 'runtime.py'))
    with output.open('x', encoding='utf8') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')
    return dict(environment=environment, image=image, definitions=len(items['items']), restarts=baseline['restarts'],
                started=baseline['started'], preimages_sha256=value['preimages_sha256'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--environment', choices=('local', 'production'), required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--items-output', type=Path, required=True)
    parser.add_argument('--expected-restarts', type=int, default=0,
                        help='Explicit reviewed historical counter; new increments always fail')
    args = parser.parse_args()
    print(json.dumps(capture(args.environment, args.output, args.items_output, args.expected_restarts)))
