"""Run directly against a disposable, networkless copy of the MariaDB engine."""
from pathlib import Path
import subprocess
import time
import unittest
import uuid


ROOT = Path(__file__).resolve().parents[2]
MIGRATION = (ROOT / 'server-mods/sql/2026-12-21-trakanon-banish.sql').read_text()
IMAGE = 'mariadb@sha256:7f22313fc130a377a44999965bcb0a08dd5b21e8502824c1b864f792f9bc66ab'

# Columns used by the migration, plus loot and unrelated spell controls.
FIXTURE = """
CREATE TABLE npc_types (id INT PRIMARY KEY, name TEXT, level INT, npc_spells_id INT, loottable_id INT);
INSERT INTO npc_types VALUES (89154,'Trakanon',65,46,331),(89181,'#Trakanon',65,46,13355),
 (89196,'#The_Fabled_Trakanon',75,1333,110044);
CREATE TABLE npc_spells (id INT PRIMARY KEY, parent_list INT, attack_proc INT, proc_chance INT,
 range_proc INT, defensive_proc INT);
INSERT INTO npc_spells VALUES (46,0,993,18,-1,-1),(1333,0,993,18,-1,-1);
CREATE TABLE spells_new (id INT PRIMARY KEY, effectid1 INT, teleport_zone TEXT);
INSERT INTO spells_new VALUES (855,83,'sebilis'),(6791,83,'sebilis'),(856,21,''),(857,36,''),(993,0,'');
CREATE TABLE npc_spells_entries (id INT PRIMARY KEY, npc_spells_id INT, spellid INT,
 type INT, minlevel INT, maxlevel INT, manacost INT, recast_delay INT, priority INT,
 resist_adjust INT, min_hp INT, max_hp INT, min_expansion INT, max_expansion INT,
 content_flags TEXT, content_flags_disabled TEXT, UNIQUE(npc_spells_id,spellid)) ENGINE=InnoDB;
INSERT INTO npc_spells_entries VALUES
 (1266,46,857,1,0,255,100,-1,0,NULL,0,0,-1,-1,NULL,NULL),
 (1270,46,855,1,0,255,-1,30,0,NULL,0,0,-1,-1,NULL,NULL),
 (20216,46,856,1,1,255,-1,-1,0,NULL,0,0,-1,-1,NULL,NULL),
 (20217,1333,6791,1,1,255,-1,-1,0,NULL,0,0,-1,-1,NULL,NULL),
 (20218,1333,6792,1,1,255,-1,-1,0,NULL,0,0,-1,-1,NULL,NULL),
 (20219,1333,6793,1,1,255,-1,-1,0,NULL,0,0,-1,-1,NULL,NULL),
 (99999,999,855,1,1,255,-1,30,0,NULL,0,0,-1,-1,NULL,NULL);
"""
STATE = 'SELECT * FROM npc_types ORDER BY id; SELECT * FROM npc_spells ORDER BY id; ' \
        'SELECT * FROM spells_new ORDER BY id; SELECT * FROM npc_spells_entries ORDER BY id;'


class TrakanonBanish(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cid = subprocess.check_output([
            'docker', 'run', '-d', '--rm', '--pull=never', '--network=none',
            '--tmpfs', '/var/lib/mysql:rw,size=1g', '-e', 'MARIADB_DATABASE=fixture',
            '-e', 'MARIADB_RANDOM_ROOT_PASSWORD=1', '-e', 'MARIADB_USER=fixture',
            '-e', 'MARIADB_PASSWORD=' + uuid.uuid4().hex, IMAGE, '--skip-networking'
        ], text=True).strip()
        cls.addClassCleanup(subprocess.check_output, ['docker', 'stop', cid])
        cls.cli = ['docker', 'exec', '-i', cid, 'sh', '-c',
                   'MYSQL_PWD="$MARIADB_PASSWORD" exec mariadb -ufixture -BN --raw fixture']
        for _ in range(60):
            if (subprocess.check_output(['docker', 'exec', cid, 'cat', '/proc/1/comm']).strip() == b'mariadbd'
                    and subprocess.run(cls.cli, input=b'SELECT 1;', capture_output=True).returncode == 0):
                return
            time.sleep(1)
        raise RuntimeError('Fixture did not start')

    def sql(self, query, error=None):
        result = subprocess.run(self.cli, input=query, capture_output=True, text=True, timeout=20)
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('ERROR ' + str(error), result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.splitlines()

    def reset_fixture(self):
        self.sql('DROP TABLE IF EXISTS npc_types,npc_spells,spells_new,npc_spells_entries;' + FIXTURE)

    def change(self, action, error=None):
        self.sql(f"SET @trakanon_action='{action}';\n" + MIGRATION, error)

    def test_only_touch_removed_and_exactly_restored(self):
        self.reset_fixture()
        before = self.sql(STATE)
        expected = [row for row in before if not row.startswith('1270\t46\t855\t')]
        self.assertEqual(len(before) - len(expected), 1)
        self.change('apply')
        self.assertEqual(self.sql(STATE), expected)
        self.change('apply', 1644)
        self.assertEqual(self.sql(STATE), expected)
        self.change('rollback')
        self.change('rollback', 1062)
        self.assertEqual(self.sql(STATE), before)

    def test_missing_action(self):
        self.reset_fixture()
        before = self.sql(STATE)
        self.sql(MIGRATION, 1644)
        self.assertEqual(self.sql(STATE), before)

    def test_rollback_never_overwrites_reused_id(self):
        self.reset_fixture()
        self.change('apply')
        self.sql('UPDATE npc_spells_entries SET id=1270 WHERE id=99999')
        before = self.sql(STATE)
        self.change('rollback', 1062)
        self.assertEqual(self.sql(STATE), before)

    def test_refuse_drift(self):
        for drift in [
            "INSERT INTO npc_types VALUES (1,'Other',65,46,1)",
            'UPDATE npc_types SET npc_spells_id=1333 WHERE id=89181',
            'UPDATE npc_spells SET parent_list=46 WHERE id=1333',
            'UPDATE npc_spells SET attack_proc=855 WHERE id=46',
            'UPDATE npc_spells_entries SET recast_delay=60 WHERE id=1270',
            'DELETE FROM npc_spells_entries WHERE spellid=857',
            'UPDATE spells_new SET effectid1=0 WHERE id=855',
        ]:
            with self.subTest(drift=drift):
                self.reset_fixture()
                self.sql(drift)
                before = self.sql(STATE)
                self.change('apply', 1644)
                self.assertEqual(self.sql(STATE), before)


if __name__ == '__main__':
    unittest.main()
