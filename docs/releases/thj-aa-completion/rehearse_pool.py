"""Rehearse both AA migrations inside a fresh, socket-only disposable MariaDB."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time

RELEASE = Path(__file__).resolve().parent
ROOT = RELEASE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import thj_aa_completion_pool as pool
from rabid_bear import sql_value

IMAGE = 'mariadb@sha256:7f22313fc130a377a44999965bcb0a08dd5b21e8502824c1b864f792f9bc66ab'


def docker(*args, data=None, check=True):
    result = subprocess.run(['docker', *args], input=data, text=True, encoding='utf-8',
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    if check and result.returncode:
        raise RuntimeError(result.stderr[-2000:])
    return result


def digest(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def seed(table, rows):
    cols = list(rows[0])
    for start in range(0, len(rows), 250):
        data = ','.join('(' + ','.join(sql_value(r[c]) for c in cols) + ')' for r in rows[start:start+250])
        yield 'INSERT INTO '+table+' ('+','.join('`'+c+'`' for c in cols)+') VALUES '+data+';'


def rehearse(container, schema_file):
    def sql(command, check=True):
        return docker('exec', '-i', container, 'mariadb', '--batch', '--raw', '--skip-column-names',
                      '--default-character-set=utf8mb4', '-uroot', data='USE probe;\n'+command, check=check)

    def snapshot(table, template, fields):
        cols = list(template)
        args = ','.join("'"+c+"',`"+c+"`" for c in cols)
        query = f'SELECT JSON_OBJECT({args}) FROM {table} ORDER BY '+','.join(fields)
        return [json.loads(line) for line in sql(query).stdout.splitlines()]

    for attempt in range(60):
        if docker('exec', container, 'mariadb', '-uroot', '-NBe',
                  'SELECT 1', check=False).stdout.strip() == '1':
            # The entrypoint temporarily starts mysqld for initialization.
            if docker('exec', container, 'cat', '/proc/1/comm').stdout.strip() in ('mariadbd','mysqld'):
                break
        time.sleep(1)
    else:
        raise RuntimeError('Disposable MariaDB did not finish initialization')

    before, _, expected, _ = pool.build()
    schemas = schema_file.read_text(encoding='utf8')
    ddl = []
    for table in pool.KEYS:
        found = re.search(r'CREATE TABLE `'+table+r'` \(.*?\) ENGINE=\w+[^;]*;', schemas, re.S)
        if not found:
            raise ValueError(f'Missing PEQ schema {table}')
        ddl.append(re.sub(r'\bENGINE=\w+', 'ENGINE=InnoDB', found.group(0)))
    docker('exec', container, 'mariadb', '-uroot', '-e', 'CREATE DATABASE probe CHARACTER SET utf8mb4')
    # EQEmu's database_update_manifest.h adds this column after the original
    # PEQ four-table conversion. The captured rows already include its values.
    ddl.extend(["ALTER TABLE aa_ability ADD COLUMN auto_grant_enabled TINYINT(4) NOT NULL DEFAULT 0 AFTER reset_on_death;",
                'CREATE TABLE spells_new(id INT PRIMARY KEY, buffduration INT, buffdurationformula INT) ENGINE=InnoDB;',
                'CREATE TABLE character_alternate_abilities(id INT, aa_id INT, aa_value INT, charges INT, PRIMARY KEY(id,aa_id)) ENGINE=InnoDB;',
                "SET SESSION sql_mode='NO_AUTO_VALUE_ON_ZERO';"])
    for table in pool.KEYS:
        ddl.extend(seed(table, before[table]))
    ddl.extend(['INSERT INTO spells_new VALUES (11069,10,3),(11070,10,3);',
                'INSERT INTO character_alternate_abilities VALUES (1,6546,3,0),(2,1021,3,0);'])
    sql('\n'.join(ddl))
    # Compare all captured columns and rows, including all unrelated content.
    def check_tables(tables):
        result = {}
        for name, fields in pool.KEYS.items():
            original = sorted(tables[name], key=lambda row: pool.key(row, fields))
            observed = snapshot(name, original[0], fields)
            if observed != original:
                raise AssertionError(f'Unexpected {name} rows or values')
            result[name] = dict(rows=len(observed), sha256=digest(observed))
        return result

    original = check_tables(before)
    forward = (RELEASE / 'pool-forward.sql').read_text()
    custom = (RELEASE / 'custom-forward.sql').read_text()
    sql('UPDATE character_alternate_abilities SET aa_value=4 WHERE id=1;')
    failure = sql(forward, False)
    assert failure.returncode and 'ownership reconciliation' in failure.stderr
    check_tables(before)
    sql('UPDATE character_alternate_abilities SET aa_value=3 WHERE id=1;')
    sql(custom)
    sql(custom)
    overlay = json.loads(pool.CUSTOM.read_text())
    staged = {k: before[k]+overlay.get(k, []) for k in pool.KEYS}
    check_tables(staged)
    sql('INSERT INTO aa_rank_prereqs (rank_id,aa_id,points) VALUES (18978,26,1);')
    failure = sql(forward, False)
    assert failure.returncode and 'Unexpected Mystical Attuning rank reference' in failure.stderr
    sql('DELETE FROM aa_rank_prereqs WHERE rank_id=18978 AND aa_id=26;')
    check_tables(staged)
    # Last spell row drifts after all AA-table groups. The InnoDB transaction
    # must restore all previously modified content while retaining that drift.
    sql('UPDATE spells_new SET buffdurationformula=77 WHERE id=11070;')
    failure = sql(forward, False)
    assert failure.returncode and 'preimage drift' in failure.stderr
    check_tables(staged)
    assert sql('SELECT id,buffdurationformula FROM spells_new ORDER BY id').stdout.splitlines() == ['11069\t3','11070\t77']
    sql('UPDATE spells_new SET buffdurationformula=3 WHERE id=11070;')
    sql(forward)
    final = check_tables(expected)
    sql(custom)
    sql(forward)
    assert check_tables(expected) == final
    rollback = (RELEASE / 'pool-rollback-after-play.sql').read_text()
    sql(rollback)
    sql(rollback)
    reverted = {k: list(expected[k]) for k in pool.KEYS}
    for g in pool.after_play_rollback(expected, before):
        name, fields = g['table'], pool.KEYS[g['table']]
        rowkey = pool.key(g['key'], fields)
        reverted[name] = [r for r in reverted[name] if pool.key(r, fields) != rowkey] + g['after']
    check_tables(reverted)
    sql(forward)
    assert check_tables(expected) == final
    assert sql('SELECT id,buffdurationformula FROM spells_new ORDER BY id').stdout.splitlines() == ['11069\t4','11070\t4']
    assert sql('SELECT id,aa_id,aa_value,charges FROM character_alternate_abilities ORDER BY id').stdout.splitlines() == [
        '1\t6546\t3\t0','2\t1021\t3\t0']
    return dict(status='passed', image=IMAGE, server=sql('SELECT VERSION()').stdout.strip(),
                before=original, after=final, full_aa_tables_verified=True,
                custom_and_pool_replay=True, late_drift_transaction_rollback=True,
                legacy_hunter_guard=True, mystical_attuning_orphan_guard=True, old_zone_rollback_replay=True,
                saved_fixture_unchanged=True, published=False,
                scope='Four captured AA tables, two spell field preimages, two synthetic ownership rows. No game service or player data.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--schema-file', type=Path, required=True,
                        help='Local EQEmu utils/sql/peq_aa_tables_post_rework.sql')
    args = parser.parse_args()
    if not args.schema_file.is_file():
        raise SystemExit('Supply a local EQEmu four-table schema')
    container = docker('run', '-d', '--rm', '--pull=never', '--network=none',
                       '--tmpfs', '/var/lib/mysql:rw,size=768m', '-e', 'MYSQL_ALLOW_EMPTY_PASSWORD=yes',
                       IMAGE).stdout.strip()
    if not re.fullmatch('[a-f0-9]{64}', container):
        raise RuntimeError('Expected a new disposable container ID')
    try:
        result = rehearse(container, args.schema_file)
    finally:
        docker('stop', '--time=15', container)
    result['disposable_container_stopped'] = True
    (RELEASE / 'sql-rehearsal.json').write_text(json.dumps(result, indent=2)+'\n',encoding='utf8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
