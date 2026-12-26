"""Rehearse a generated install and guarded inverse in one disposable MariaDB."""
import argparse
import json
import subprocess
import sys
import uuid
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import velious_spells as v

SCHEMA = """
CREATE DATABASE rehearsal;
USE rehearsal;
CREATE TABLE merchantlist (
 merchantid int NOT NULL DEFAULT 0,
 slot int unsigned NOT NULL DEFAULT 0,
 item int NOT NULL DEFAULT 0,
 faction_required smallint NOT NULL DEFAULT -100,
 level_required tinyint unsigned NOT NULL DEFAULT 0,
 min_status tinyint unsigned NOT NULL DEFAULT 0,
 max_status tinyint unsigned NOT NULL DEFAULT 255,
 alt_currency_cost smallint unsigned NOT NULL DEFAULT 0,
 classes_required int NOT NULL DEFAULT 65535,
 probability int NOT NULL DEFAULT 100,
 bucket_name varchar(100) NOT NULL DEFAULT '',
 bucket_value varchar(100) NOT NULL DEFAULT '',
 bucket_comparison tinyint unsigned DEFAULT 0,
 min_expansion tinyint NOT NULL DEFAULT -1,
 max_expansion tinyint NOT NULL DEFAULT -1,
 content_flags varchar(100) DEFAULT NULL,
 content_flags_disabled varchar(100) DEFAULT NULL,
 PRIMARY KEY (merchantid,slot),
 UNIQUE KEY merchantid (merchantid,item)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;
CREATE TABLE items (id int PRIMARY KEY, scrolleffect int, classes int, price int, itemtype int);
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('classic', type=Path, help='1,747 Classic rows as merchantid,slot,item TSV')
    args = parser.parse_args()
    v.generate()
    entries = [tuple(map(int, row.split())) for row in args.classic.read_text().splitlines()]
    if len(entries) != 1747 or not all(len(row) == 3 for row in entries):
        raise ValueError('Invalid Classic fixture')
    baseline = ','.join('(%d,%d,%d)' % row for row in entries)
    items = sorted({(int(r['item']), int(r['id']), int(r['classes']), int(r['price'])) for r in v.roster()})
    values = ','.join('(%d,%d,%d,%d,20)' % row for row in items)
    name = 'nc-velious-stock-' + uuid.uuid4().hex[:12]
    subprocess.run(['docker','run','--pull=never','--rm','--network','none','-d','--name',name,
                    '--tmpfs','/var/lib/mysql:rw,size=512m','-e','MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1',
                    'mariadb:10.11','--skip-networking'], check=True, capture_output=True)

    def sql(text, error=None):
        target = subprocess.run(['docker','exec','-i',name,'mariadb','-BN','-uroot'], input=text,
                                capture_output=True, text=True, timeout=45)
        if error:
            if target.returncode == 0 or error not in target.stderr:
                raise AssertionError(target.stderr[-600:])
        elif target.returncode != 0:
            raise RuntimeError(target.stderr[-600:])
        return target.stdout

    try:
        for _ in range(90):
            if subprocess.run(['docker','exec',name,'sh','-c',
                               'test "$(cat /proc/1/comm)" = mariadbd && mariadb-admin ping -uroot'],
                              capture_output=True).returncode == 0:
                break
            time.sleep(1)
        else:
            raise TimeoutError('MariaDB did not reach final PID 1')
        sql(SCHEMA + 'INSERT INTO merchantlist(merchantid,slot,item) VALUES ' + baseline +
            ';\nINSERT INTO items VALUES ' + values + ';\n')
        db = 'USE rehearsal;\n'
        install, undo = db + v.SQL.read_text(), db + v.UNDO.read_text()
        sql(install, 'Unexpected tunnel row count')
        sql(db + v.stock.insert_sql())
        dump = db + 'SELECT * FROM merchantlist ORDER BY merchantid,slot;'
        original = sql(dump)
        sql(db + 'UPDATE items SET price=price+1 WHERE id=19507;')
        sql(install, 'Velious scroll definition drift')
        sql(db + 'UPDATE items SET price=price-1 WHERE id=19507;')
        sql(db + 'UPDATE merchantlist SET item=999999 WHERE merchantid=99300 AND slot=1;')
        sql(install, 'Classic spell stock drift')
        sql(db + f'UPDATE merchantlist SET item={dict(((m,s),i) for m,s,i in entries)[99300,1]} WHERE merchantid=99300 AND slot=1;')
        assert sql(dump) == original
        sql(install)
        sql(install, 'Unexpected tunnel row count')
        after = sql(dump)
        assert len(after.splitlines()) == 1957 + len(v.additions(v.roster()))
        sql(db + 'UPDATE merchantlist SET level_required=1 WHERE min_expansion=2;')
        sql(undo, 'Velious spell stock mismatch')
        sql(db + 'UPDATE merchantlist SET level_required=0 WHERE min_expansion=2;')
        assert sql(dump) == after
        sql(undo)
        assert sql(dump) == original
        print(json.dumps({'before': len(original.splitlines()), 'after': len(after.splitlines()),
                          'inverse': 'exact', 'rejections': 5}))
    finally:
        subprocess.run(['docker','stop','--time','20',name], check=True, capture_output=True)


if __name__ == '__main__':
    main()
