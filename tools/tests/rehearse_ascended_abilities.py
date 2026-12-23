"""Run only with a local MariaDB binary in bootstrap mode and an empty temporary directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ascended_abilities as a


def fixture():
    yield 'CREATE DATABASE rehearsal;'
    yield 'USE rehearsal;'
    before, after = zip(*a.item_rows())
    refs = {**a.content.REFERENCE_FIELDS, **a.content.SAVED_SPELL_FIELDS}
    for table, row in [('items', before[0]), ('spells_new', a.spell_rows()[0]),
                       ('db_str', dict(id=0, type=6, value=''))]:
        cols = dict(row)
        for col in refs.pop(table, ()):
            cols.setdefault(col, 0)
        fields = ','.join(f'`{k}` ' + ('VARBINARY(512)' if isinstance(v, str)
                          else 'DOUBLE' if isinstance(v, float) else 'BIGINT') for k, v in cols.items())
        primary = 'id,type' if table == 'db_str' else 'id'
        yield f'CREATE TABLE {table} ({fields},PRIMARY KEY({primary})) ENGINE=InnoDB;'
    for table, columns in refs.items():
        fields = ','.join(f'`{k}` BIGINT' for k in columns)
        yield f'CREATE TABLE {table} ({fields}) ENGINE=InnoDB;'
    for row in before:
        yield a.insert('items', row)
    for name, rows in [('original', before), ('wanted', after)]:
        yield f'CREATE TABLE {name} LIKE items;'
        for row in rows:
            yield a.insert(name, row)


def sql(action):
    prefix, rest = a.migration(action).split('DELIMITER //\n')
    body, suffix = rest.split('END//\nDELIMITER ;\n')
    # Bootstrap breaks lines after 20,000 bytes even inside a comparison.
    statement = ' '.join(body.splitlines()).replace(' AND ', '\nAND ') + ' END;'
    return prefix.splitlines()[1:] + [statement] + suffix.splitlines()


def identical(table):
    return (f'BEGIN NOT ATOMIC IF EXISTS (SELECT * FROM items EXCEPT SELECT * FROM {table}) '
            f'OR EXISTS (SELECT * FROM {table} EXCEPT SELECT * FROM items) THEN '
            "SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='unintended changes'; END IF; END;")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mysqld', type=Path)
    args = parser.parse_args()
    with TemporaryDirectory(prefix='nc-abilities-') as tmp:
        def run(lines, error=None):
            proc = subprocess.run([str(args.mysqld), '--no-defaults', '--bootstrap', '--skip-networking',
                                   '--datadir='+tmp, '--innodb-buffer-pool-size=32M', '--console'],
                                  input=('\n'.join(lines)+'\n').encode(), capture_output=True, timeout=90)
            log = (proc.stdout + proc.stderr).decode(errors='replace')
            if (error and (not proc.returncode or error not in log)) or (not error and proc.returncode):
                raise RuntimeError(log[:950]+log[-550:])

        start = 'USE rehearsal;'
        install, disable = sql('apply'), sql('disable')
        run(fixture())
        for bad, undo, expected in [
            ('UPDATE items SET maxcharges=-1 WHERE id=605712;', 'UPDATE items SET maxcharges=10 WHERE id=605712;', 'item drift'),
            ('UPDATE items SET recasttype=92 WHERE id=960399;', 'UPDATE items SET recasttype=91 WHERE id=960399;', 'item drift'),
            ('UPDATE items SET scrolleffect=44400 WHERE id=604555;', 'UPDATE items SET scrolleffect=NULL WHERE id=604555;', 'reference collision'),
            ('INSERT INTO db_str VALUES (44405,6,"occupied");', 'DELETE FROM db_str;', 'spell or text drift'),
            ('INSERT INTO character_buffs VALUES (44401);', 'DELETE FROM character_buffs;', 'reference collision'),
        ]:
            run([start, bad, *install], expected)
            run([start, undo, identical('original')])
        run([start, *install, identical('wanted'), *install, identical('wanted')])
        run([start, 'UPDATE spells_new SET cast_time=10 WHERE id=44404;', *disable], 'spell or text drift')
        run([start, 'UPDATE spells_new SET cast_time=0 WHERE id=44404;', 'INSERT INTO character_buffs VALUES (44400);',
             *disable, identical('original'), *disable, identical('original'), *install, identical('wanted')])
        print('PASS apply, replay, disable, disable replay, re-enable, saved buff and six conflict controls')


if __name__ == '__main__':
    main()
