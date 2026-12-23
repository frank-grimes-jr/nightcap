"""Rehearse the real MariaDB block with the private audit export, offline only."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import csv
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from ascended_clicks import SQL, changes


def fixture(audit):
    with (audit / 'review.csv').open(encoding='utf-8-sig', newline='') as f:
        reviewed = list(csv.DictReader(f))
    expected = {int(r['ascended_id']): int(r['proposed_ms']) for r in reviewed
                if r['review'] in ('Try instant', 'Shorten')}
    assert expected == {k: v['new_ms'] for k, v in changes().items()}
    original = {int(r['ascended_id']) for r in reviewed}
    ids = original | {int(r['comparison_id']) for r in reviewed if r['comparison_id']}
    ids.update(k-offset for k in original if 600000 < k < 800000 for offset in (400000, 200000))
    items, spells = {}, {}
    with (audit / 'content.ndjson').open(encoding='utf8') as f:
        for line in f:
            row = json.loads(line)
            if row[0] in ('item', 'custom') and row[1] in ids:
                items[row[1]] = row[1:]
            if row[0] == 'spell':
                spells[row[1]] = row[1:5] + row[11:15] + row[19:31]
    assert set(items) == ids and len(original) == 209
    columns = ('id Name slots itemclass itemtype classes races deity reqlevel reclevel minstatus '
               'clickeffect clicktype clicklevel clicklevel2 casttime casttime_ recastdelay recasttype '
               'maxcharges stackable augtype bagslots loregroup nodrop').split()
    spell_fields = 'id name targettype goodEffect'.split() + [
        f'{key}{i+1}' for key, count in [('components', 4), ('effectid', 12)] for i in range(count)]

    def table(name, fields, rows):
        schema = ','.join(f'{field} ' + ('VARBINARY(128)' if field.lower() == 'name' else 'BIGINT')
                          for field in fields)
        yield f'CREATE TABLE {name} ({schema},PRIMARY KEY(id)) ENGINE=InnoDB;'
        for row in rows:
            assert len(row) == len(fields)
            values = ','.join(str(v) if isinstance(v, int) else '0x'+v.encode().hex() for v in row)
            yield f'INSERT INTO {name} VALUES ({values});'

    yield 'CREATE DATABASE rehearsal;'
    yield 'USE rehearsal;'
    yield from table('items', columns, items.values())
    yield from table('spells_new', spell_fields, [spells[k] for k in {v[11] for v in items.values()} if k > 0])
    yield 'CREATE TABLE original LIKE items;'
    yield 'INSERT INTO original SELECT * FROM items;'
    yield 'CREATE TABLE wanted LIKE items;'
    yield 'INSERT INTO wanted SELECT * FROM items;'
    for k, ms in expected.items():
        secondary = ms if k in (960399, 960413) else 0
        yield f'UPDATE wanted SET casttime={ms},casttime_={secondary} WHERE id={k};'
    print(f'{len(items)} audit rows, {len(expected)} changed, {len(items)-len(expected)} controls')


def identical(name):
    return (f'BEGIN NOT ATOMIC IF EXISTS (SELECT * FROM items EXCEPT SELECT * FROM {name}) '
            f'OR EXISTS (SELECT * FROM {name} EXCEPT SELECT * FROM items) THEN '
            "SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected item diff'; END IF; END;")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('audit', type=Path)
    parser.add_argument('mysqld', type=Path)
    args = parser.parse_args()
    # Bootstrap accepts one statement per line instead of client-side DELIMITER.
    block = SQL.read_text(encoding='utf8').split('DELIMITER //\n')[1].split('END//')[0]
    block = ' '.join(block.splitlines()) + 'END;'
    with TemporaryDirectory(prefix='nc-ascended-') as tmp:
        def run(lines, error=None):
            proc = subprocess.run([str(args.mysqld), '--no-defaults', '--bootstrap', '--skip-networking',
                                   '--datadir='+tmp, '--innodb-buffer-pool-size=32M', '--console'],
                                  input=('\n'.join(lines)+'\n').encode(), capture_output=True, timeout=90)
            log = (proc.stdout + proc.stderr).decode(errors='replace')
            if (error and (not proc.returncode or error not in log)) or (not error and proc.returncode):
                raise RuntimeError(log[-1800:])

        apply = "SET @ascended_click_action='apply';"
        reverse = "SET @ascended_click_action='rollback';"
        start = 'USE rehearsal;'
        run(fixture(args.audit))
        run([start, apply, block, identical('wanted'), block, identical('wanted')])
        run([start, identical('wanted'), reverse, block, identical('original'), block, identical('original')])
        run([start, block], 'Specify ascended_click_action')
        for bad in ('UPDATE items SET casttime=0 WHERE id=960399;',
                    'UPDATE items SET recasttype=92 WHERE id=960413;',
                    'UPDATE items SET maxcharges=-1 WHERE id=605712;',
                    'DELETE FROM items WHERE id=810650;',
                    'UPDATE spells_new SET components1=13068 WHERE id=80;'):
            run([start, bad, 'CREATE TABLE drift AS SELECT * FROM items;', apply, block], 'Ascended item or spell drift')
            run([start, identical('drift'), 'DROP TABLE drift;', 'DELETE FROM items;',
                 'INSERT INTO items SELECT * FROM original;', 'UPDATE spells_new SET components1=-1 WHERE id=80;'])
        run([start, identical('original')])
        print('PASS apply, replay, inverse, inverse replay, invalid action and five drift controls')


if __name__ == '__main__':
    main()
