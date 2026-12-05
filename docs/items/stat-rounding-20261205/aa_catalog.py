"""Read-only complete public AA catalog fingerprints; never owner tables."""
import hashlib
import re

TABLES = ('aa_ability', 'aa_ranks', 'aa_rank_effects', 'aa_rank_prereqs')


def digest(raw):
    return hashlib.sha256(raw.encode()).hexdigest()


def capture(sql):
    engines = sql("SELECT table_name,engine FROM information_schema.tables WHERE table_schema=DATABASE() AND table_name IN ("
                  + ','.join("'" + t + "'" for t in TABLES) + ') ORDER BY table_name;')
    assert dict(line.split('\t') for line in engines.splitlines()) == dict.fromkeys(TABLES, 'InnoDB'), 'AA tables must support consistent snapshot'
    metadata = {}
    for table in TABLES:
        raw = sql('SHOW FULL COLUMNS FROM `' + table + '`;')
        columns = [line.split('\t')[0] for line in raw.splitlines()]
        assert columns and len(columns) == len(set(columns))
        assert all(re.fullmatch('[A-Za-z_][A-Za-z0-9_]*', c) for c in columns)
        metadata[table] = (raw, columns, sql('SHOW CREATE TABLE `' + table + '`;'))
    queries = ['SET NAMES utf8mb4;', 'SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;',
               'START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;']
    for table, (_, columns, _) in metadata.items():
        parts = ["IFNULL(HEX(CAST(`" + c + "` AS CHAR CHARACTER SET utf8mb4)),'NULL')" for c in columns]
        queries.append("SELECT '" + table + "',SHA2(CONCAT_WS('|'," + ','.join(parts)
                       + '),256) AS fingerprint FROM `' + table + '` ORDER BY fingerprint;')
    queries.append('ROLLBACK;')
    rows = {table: [] for table in TABLES}
    for line in sql(' '.join(queries)).splitlines():
        table, value = line.split('\t')
        assert table in rows and re.fullmatch('[0-9a-f]{64}', value)
        rows[table].append(value)
    result = {}
    for table, (raw, _, ddl) in metadata.items():
        assert sql('SHOW FULL COLUMNS FROM `' + table + '`;') == raw, 'AA schema changed during capture'
        assert sql('SHOW CREATE TABLE `' + table + '`;') == ddl, 'AA table definition changed during capture'
        assert rows[table] == sorted(rows[table]), 'Unordered AA fingerprint stream'
        assert rows[table], 'Unexpected empty AA catalog'
        result[table] = dict(schema_sha256=digest(raw + '\n' + ddl), row_count=len(rows[table]),
                             rows_sha256=digest(''.join(value + '\n' for value in rows[table])))
    return result


def verify(sql, expected):
    assert set(expected) == set(TABLES), 'Incomplete AA catalog proof'
    actual = capture(sql)
    assert actual == expected, 'Public AA catalog drift'
    return actual
