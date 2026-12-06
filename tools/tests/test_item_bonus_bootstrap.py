import re
import json
import sqlite3
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import item_bonus_bootstrap as sql
import item_bonus_scope as policy


class BonusBootstrapTests(unittest.TestCase):
    def test_sql_selection_matches_classifier_for_authored_and_adversarial_rows(self):
        from dungeon_catalog import items
        from last_lantern_content import compile_items
        from chapterhouse_content import compile_rows as chapterhouse
        from warhelm_content import compile_rows as warhelm
        from zone_hunt import items as hunt_items
        rows = {r['values']['id']: r['values'] for r in items()}
        for row in compile_items() + chapterhouse()['items'] + warhelm()['items']:
            rows[row['id']] = row
        catalog = json.loads((Path(__file__).resolve().parents[2] /
                              'docs/releases/zone-loot-20261009/approved-catalog.json').read_text())
        for definition in hunt_items(catalog):
            rows[definition['id']] = definition['values']
        def add(ident, name, **extra):
            row = dict(id=ident, Name=name, itemclass=0, slots=2, augtype=0)
            row.update(extra); rows[ident] = row
        add(123, "Normal's Ring")
        add(200123, "Normal's Ring (Polished)")
        add(400123, "Normal's Ring (exalted)")
        add(600123, "Normal's Ring (Ascended)")
        add(800123, "Normal's Ring (Ascended)")
        add(5532, 'Epic'); add(805532, 'Epic (Ascended)')
        for ident in policy.NORMAL_TIER_EXCLUSIONS:
            add(ident, 'Excluded Epic')
            for offset, quality in policy.TIER_SUFFIXES[:3]:
                add(offset+ident, f'Excluded Epic ({quality})')
        add(805532, 'Excluded Epic (Ascended)')
        add(150, 'Bag', itemclass=1, slots=0); add(200150, 'Bag (Polished)')
        add(151, 'Unworn', slots=0); add(200151, 'Unworn (Polished)')
        add(200124, 'Missing (Polished)')
        add(124, 'Augment', augtype=1, slots=0)
        add(1048576, 'Invalid', augtype=1)
        db = sqlite3.connect(':memory:')
        db.create_function('CONCAT', 2, lambda a, b: None if a is None else a+b)
        db.execute('CREATE TABLE items(id INTEGER PRIMARY KEY,Name TEXT,itemclass INT,slots INT,augtype INT)')
        db.executemany('INSERT INTO items VALUES(?,?,?,?,?)',
                       [(r['id'],r['Name'],r.get('itemclass',0),r.get('slots',0),r.get('augtype',0)) for r in rows.values()])
        selected = {r[0] for r in db.execute('SELECT a.id FROM items a '+sql.joins()+' WHERE '+sql.scope_predicate())}
        expected = {r['id'] for r in rows.values() if policy.classify(r,rows) != 'outside'}
        self.assertEqual(selected, expected)
        db.close()

    def test_generated_update_only_assigns_four_bonus_fields(self):
        source = sql.bootstrap_sql()
        update = source.split(' UPDATE items a', 1)[1].split(' SET ', 1)[1].split('\n WHERE ', 1)[0]
        self.assertEqual(set(re.findall(r'a\.(\w+)=CASE', update)), set(sql.FIELDS))
        for field in sql.FIELDS:
            self.assertIn(f'a.{field}>0 AND a.{field}<=2147483645', update)
            self.assertIn(f'ELSE a.{field} END', update)
        self.assertIn("SIGNAL SQLSTATE '45000'", source)
        self.assertNotIn('DELETE ', source)

    def test_forged_authored_name_trips_sql_identity_guard(self):
        ident, name = next(iter(policy.authored_scaled().items()))
        db = sqlite3.connect(':memory:')
        db.execute('CREATE TABLE items(id INT,Name TEXT,itemclass INT,slots INT,augtype INT)')
        db.execute('INSERT INTO items VALUES(?,?,0,2,0)', (ident, name+' forged'))
        self.assertEqual(db.execute('SELECT COUNT(*) FROM items a WHERE '+sql.eligible()+' AND NOT '+sql.authored_predicate()).fetchone()[0], 1)
        db.close()


if __name__ == '__main__':
    unittest.main()
