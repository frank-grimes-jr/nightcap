"""Scoped public-spawn extension of the retained binary lifecycle.

No CLI, implicit activation, rollback, cache rebuild, or production activation.
The caller authenticates the immutable package/helpers before constructing this
adapter. Actual SQL is only the hash-pinned, reviewed forward file while stopped.
"""
import hashlib
import json
from pathlib import Path
import re
import time

SCOPES = {
    'spawngroup': 'id=9310000',
    'spawnentry': 'spawngroupID=9310000 OR npcID=39138',
    'spawn2': 'id=9310000 OR spawngroupID=9310000',
}
TERMINAL = ('activation-started.json', 'held.json', 'opening.json', 'deployed.json',
            'recovery-started.json', 'independent-verified.json', 'spawn-sql-started.json')


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def literal(value):
    if value is None:
        return 'NULL'
    # Hex literals avoid dependence on SQL quoting mode and backslash handling.
    return "CONVERT(X'" + str(value).encode().hex() + "' USING utf8mb4)"


def parse_columns(raw):
    rows = [line.split('\t') for line in raw.splitlines()]
    # Runtime.sql strips complete command output, including the final empty
    # Extra field's tab. Reconstruct only that final field, never an interior,
    # default or key field; retain all six values for the exact schema comparison.
    if rows and len(rows[-1]) == 5:
        rows[-1].append('')
    assert rows and all(len(row) == 6 for row in rows), 'Malformed SHOW COLUMNS result'
    return rows


class SpawnProjection:
    def __init__(self, before, after):
        self.before, self.after = before, after
        assert before['scopes'] == after['scopes'] == SCOPES
        assert before['schemas'] == after['schemas']
        assert before['protected'] == after['protected']
        assert before['checks'] == after['checks'] and not any(before['checks'].values())
        assert before['rows'].keys() == after['rows'].keys()
        for table, rows in before['rows'].items():
            if table not in SCOPES:
                assert rows == after['rows'][table], 'Unexpected nonspawn change: '+table
            else:
                assert not rows and len(after['rows'][table]) == 1
                columns = [c[0] for c in before['schemas'][table]['columns']]
                assert set(after['rows'][table][0]) == set(columns)
                assert all(re.fullmatch(r'[A-Za-z0-9_]+', c) for c in columns)
        group, entry, spawn = (after['rows'][t][0] for t in SCOPES)
        assert group['id'] == entry['spawngroupID'] == spawn['spawngroupID'] == spawn['id'] == '9310000'
        assert entry['npcID'] == '39138' and spawn['zone'] == 'hole' and spawn['version'] == '0'

    def inside(self, sql, state):
        assert state in ('before', 'after')
        expected = self.before if state == 'before' else self.after
        for table, scope in SCOPES.items():
            rows = expected['rows'][table]
            assert sql(f'SELECT COUNT(*) FROM `{table}` WHERE {scope};').strip() == str(len(rows)), table
            for row in rows:
                # Numeric columns coerce the pinned numeric literals to their native
                # storage type, avoiding false drift on FLOAT textual formatting.
                clauses = []
                types = {c[0]: c[1] for c in expected['schemas'][table]['columns']}
                for key, value in row.items():
                    if types[key].startswith(('float', 'double', 'decimal', 'int', 'smallint', 'tinyint', 'bigint', 'mediumint')) and value is not None:
                        assert re.fullmatch(r'-?\d+(?:\.\d+)?', str(value)), (table, key)
                        kind = 'FLOAT' if types[key].startswith('float') else 'DOUBLE' if types[key].startswith('double') else None
                        wanted = f'CAST({value} AS {kind})' if kind else str(value)
                    else:
                        wanted = literal(value)
                    clauses.append(f'`{key}` <=> {wanted}' if types[key].startswith(('float', 'double', 'decimal', 'int', 'smallint', 'tinyint', 'bigint', 'mediumint')) else f'BINARY CAST(`{key}` AS CHAR) <=> BINARY {wanted}')
                assert sql(f'SELECT COUNT(*) FROM `{table}` WHERE '+ ' AND '.join(clauses)+';').strip() == '1', table
        return {'state': state, 'counts': {t: len(expected['rows'][t]) for t in SCOPES}}

    def outside(self, sql):
        result = {}
        for table, scope in SCOPES.items():
            columns = self.before['schemas'][table]['columns']
            assert parse_columns(sql(f'SHOW COLUMNS FROM `{table}`;')) == columns, 'Spawn schema drift: '+table
            fields = ','.join(literal(c[0])+f',CAST(`{c[0]}` AS '+('DOUBLE' if c[1].startswith('float') else 'CHAR')+')' for c in columns)
            # Individual full-row SHA256 values avoid transferring all public row
            # values or truncation through GROUP_CONCAT; sort independently of scan order.
            lines = sql(f'SELECT SHA2(JSON_OBJECT({fields}),256) FROM `{table}` WHERE NOT ({scope});').splitlines()
            assert all(re.fullmatch('[0-9a-f]{64}', line) for line in lines)
            normalized = sorted(lines)
            result[table] = dict(rows=len(normalized), sha256=hashlib.sha256(('\n'.join(normalized)+'\n').encode()).hexdigest())
        return result

    def verify(self, sql, state, outside):
        result = self.inside(sql, state)
        assert self.outside(sql) == outside, 'Unrelated spawn content drift'
        for table, scope in self.before['protected'].items():
            rows = self.before['rows'][table]
            assert sql(f'SELECT COUNT(*) FROM `{table}` WHERE {scope};').strip() == str(len(rows)), table
            for index, row in enumerate(rows):
                clauses = [f'BINARY CAST(`{k}` AS CHAR) <=> BINARY {literal(v)}' for k,v in row.items()]
                precise = self.before['precise'][table][index]
                clauses += [f'CAST(`{k}` AS DOUBLE) <=> '+('NULL' if v is None else str(v)) for k,v in precise.items()]
                assert sql(f'SELECT COUNT(*) FROM `{table}` WHERE '+' AND '.join(clauses)+';').strip() == '1', table
        return result


def apply_forward(rt, projection, outside, lock):
    """Only call after admission drain, clean stop, full backup and boot lock."""
    # assert_closed needs a running world's IsLocked RPC on LocalDev. Once
    # stopped, admission safety is proved by process state and the verified
    # locked startup configuration, not an RPC to the stopped process.
    rt.assert_stopped()
    assert json.loads((rt.stage/'locked-boot.json').read_bytes()) == lock
    rt.ensure_locked_boot(lock)
    assert not (rt.stage/'spawn-sql-started.json').exists(), 'Never replay uncertain SQL'
    forward = rt.stage/'yael-forward.sql'
    assert sha(forward) == rt.m['files']['yael-forward.sql']
    projection.verify(rt.sql, 'before', outside)
    rt.save('spawn-sql-started.json', dict(forward_sha256=sha(forward)))
    rt.sql(forward.read_text(encoding='utf8'))
    proof = projection.verify(rt.sql, 'after', outside)
    rt.save('spawn-sql-verified.json', proof)


def verify(rt, policy, prepared, projection, binary, candidate=False, closed=False):
    # Keep all retained native/cache/item/AA/client/config checks unchanged.
    current = binary.verify(rt, policy, prepared, candidate, closed)
    projection.verify(rt.sql, 'after' if candidate else 'before', prepared['spawn_outside'])
    return current


def activate_local(rt, policy, prepared, authorization, projection, binary, check=verify):
    assert __debug__ and rt.m['environment'] == 'local', 'Production requires separate reviewed promotion'
    assert not any((rt.stage/n).exists() for n in TERMINAL), 'Never replay uncertain activation'
    assert authorization['status'] == 'PASS' and authorization['source'] == rt.m['source']
    assert authorization['environment'] == 'local'
    assert 0 <= time.time()-authorization['captured_unix'] <= 900
    assert all(re.fullmatch('[0-9a-f]{40}', authorization[k]) for k in ('source', 'test'))
    assert prepared['manifest'] == sha(rt.stage/'manifest.json') and prepared['image'] == rt.candidate
    assert prepared['spawn_rehearsal']['status'] == 'PASS'
    assert prepared['spawn_rehearsal']['forward_sha256'] == rt.m['files']['yael-forward.sql']
    rt.check_locks(); rt.storage(); rt.assert_open_zero()
    current = check(rt, policy, prepared, projection, binary)
    assert current['started'] == prepared['baseline']['started'] and current['workers'] == prepared['baseline']['workers']
    rt.assert_open_zero()
    rt.save('activation-started.json', dict(manifest=prepared['manifest'], image=prepared['image'], ancestry=authorization))
    stopping = opening = False
    try:
        rt.close_admission(); rt.assert_closed(); rt.assert_generation(prepared['baseline'])
        rt.save('admission-drained.json', {'zero_players': True})
        stopping = True
        rt.stop(); rt.save('stopped.json', {'clean': True})
        saved, market = rt.saved(), rt.market()
        rt.aa_check()
        copied = rt.backup()
        assert copied['gzip_integrity'] and sha(copied['path']) == copied['sha256']
        rt.save('backup.json', copied)
        rt.storage()
        assert rt.saved() == saved and rt.market() == market
        lock = rt.lock_boot(prepared['baseline'])
        rt.save('locked-boot.json', lock); rt.ensure_locked_boot(lock)
        rt.stopped_guard(prepared)
        assert policy.verify(rt.sql, 'after') == prepared['items']
        rt.contract('after'); rt.aa_check()
        apply_forward(rt, projection, prepared['spawn_outside'], lock)
        assert rt.saved() == saved and rt.market() == market
        expected = rt.boot_state(saved)
        rt.select(prepared['image']); rt.start()
        current = check(rt, policy, prepared, projection, binary, candidate=True, closed=True)
        assert rt.saved() == expected
        rotation = rt.verify_market(market, current['started'])
        rt.restore_boot(lock)
        rt.save('boot-config-restored.json', {'sha256': prepared['baseline']['config_sha256']})
        rt.assert_closed(); rt.assert_config(prepared['baseline'])
        assert rt.saved() == expected
        rt.save('verified-closed.json', dict(started=current['started'], market=rotation))
        rt.save('opening.json', {'image': prepared['image']})
        opening = True
        rt.open_admission()
        final = check(rt, policy, prepared, projection, binary, candidate=True)
        assert final['started'] == current['started']
        rt.assert_open()
        rt.save('deployed.json', dict(status='PASS', image=prepared['image'], source=rt.m['source'],
            manifest=prepared['manifest'], backup=copied['sha256'], player_qa='open',
            spawn_sql_sha256=rt.m['files']['yael-forward.sql']))
    except BaseException:
        try:
            rt.hold(stopping and not opening)
        finally:
            rt.save('held.json', dict(stop_attempted=stopping, opening_attempted=opening))
        raise
