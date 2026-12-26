"""Private MariaDB bootstrap rehearsal. No network, account or runtime access."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SQL = (ROOT / 'docs/velious/kael.sql').read_text(encoding='utf-8')
STOCK = json.loads((ROOT / 'docs/quests/warhelm/local-content.json').read_bytes())
MYSQLD = os.getenv('NIGHTCAP_TEST_MYSQLD') or shutil.which('mysqld')

INSTANCE_TABLES = (
    'character_bind character_corpses character_instance_safereturns dynamic_zones '
    'adventure_details nightcap_dungeon_runs nightcap_lantern_runs player_event_logs '
    'data_buckets merchantlist_temp zone_state_spawns spawn2_disabled spawn_condition_values respawn_times'
).split()


def schema():
    yield 'CREATE DATABASE velious_fixture;'
    yield 'USE velious_fixture;'
    yield ('CREATE TABLE instance_list(id INT PRIMARY KEY AUTO_INCREMENT,zone INT,version INT,'
           'is_global INT,start_time INT UNSIGNED,duration INT,expire_at BIGINT,never_expires INT,'
           'notes VARCHAR(50)) ENGINE=InnoDB;')
    yield 'INSERT INTO instance_list VALUES(101,113,0,0,1,3600,3601,0,"other run");'
    for name in INSTANCE_TABLES:
        yield f'CREATE TABLE {name}(instance_id INT);'
    yield 'ALTER TABLE spawn2_disabled ADD spawn2_id INT, ADD disabled INT;'
    yield 'CREATE TABLE instance_list_player(id INT);'
    yield 'CREATE TABLE character_data(zone_instance INT);'
    yield 'CREATE TABLE buyer(char_zone_instance_id INT);'
    yield 'CREATE TABLE trader(char_zone_instance_id INT);'
    yield ('CREATE TABLE raid_details(marked_npc_1_instance_id INT,marked_npc_2_instance_id INT,'
           'marked_npc_3_instance_id INT);')
    yield ('CREATE TABLE zone(zoneidnumber INT,version INT,short_name VARCHAR(32),expansion INT,'
           'min_level INT,min_status INT,bypass_expansion_check INT,canbind INT);')
    yield "INSERT INTO zone VALUES(113,0,'kael',2,50,0,1,0);"
    yield 'CREATE TABLE content_flags(flag_name VARCHAR(100),enabled INT);'
    yield 'CREATE TABLE doors(zone VARCHAR(32),dest_zone VARCHAR(32),dest_instance INT);'
    yield "INSERT INTO doors VALUES('kael','NONE',0);"
    yield ('CREATE TABLE zone_points(id INT,zone VARCHAR(32),number INT,target_zone_id INT,'
           'version INT,target_instance INT,zoneinst INT);')
    yield ("INSERT INTO zone_points VALUES(582,'eastwastes',2,113,0,0,0),(787,'wakening',2,113,0,0,0),"
           "(950,'skyshrine',43,113,0,0,0),(879,'kael',1,30,0,0,0),(880,'kael',2,30,0,0,0);")
    yield ('ALTER TABLE zone_points ADD is_virtual INT DEFAULT 0, ADD min_expansion INT DEFAULT -1, ADD max_expansion INT DEFAULT -1,'
           'ADD content_flags VARCHAR(100), ADD content_flags_disabled VARCHAR(100),'
           'ADD target_x FLOAT, ADD target_y FLOAT, ADD target_z FLOAT, ADD target_heading FLOAT;')
    yield 'UPDATE zone_points SET target_x=-653.84,target_y=-11.95,target_z=124,target_heading=65.9 WHERE id=582;'
    yield 'UPDATE zone_points SET target_x=3190,target_y=-133,target_z=-395,target_heading=384 WHERE id=787;'
    yield 'UPDATE zone_points SET target_x=-6974,target_y=2174,target_z=-61.0625,target_heading=0 WHERE id IN(879,880);'
    yield ('CREATE TABLE spawn2(id INT PRIMARY KEY, spawngroupID INT,zone VARCHAR(32),version INT,'
           'x FLOAT(14,6),y FLOAT(14,6),z FLOAT(14,6),heading FLOAT(14,6),respawntime INT,variance INT,'
           'pathgrid INT,path_when_zone_idle INT,_condition INT,cond_value INT,animation INT,'
           'min_expansion INT,max_expansion INT,content_flags VARCHAR(100),content_flags_disabled VARCHAR(100));')
    yield ('CREATE TABLE spawnentry(spawngroupID INT,npcID INT,chance INT,condition_value_filter INT,'
           'min_time INT,max_time INT,min_expansion INT,max_expansion INT,content_flags VARCHAR(100),'
           'content_flags_disabled VARCHAR(100));')
    for table in ('spawn2', 'spawnentry'):
        # Reproduce the existing warhelm migration's two stock gates only.
        rows = STOCK[table]
        cols = list(rows[0])
        for first in range(0, len(rows), 32):
            parts = []
            for row in rows[first:first+32]:
                if table == 'spawn2':
                    row = dict(row, min_expansion=2,content_flags='nightcap_kael_stock_disabled')
                parts.append('(' + ','.join('NULL' if row[c] is None else repr(row[c]) for c in cols) + ')')
            yield f"INSERT INTO {table} ({','.join(cols)}) VALUES {','.join(parts)};"
    yield ("INSERT INTO spawn2 (id,zone,version,min_expansion,spawngroupID) VALUES"
           "(9230025,'kael',0,0,998860),(9230026,'kael',0,0,999240);")


class Kael(unittest.TestCase):
    def test_single_additive_write(self):
        operations = re.findall(r'^\s*(INSERT INTO|DELETE FROM|UPDATE|REPLACE INTO|ALTER TABLE|DROP TABLE|TRUNCATE)\s+(\w+)',
                                SQL, re.M | re.I)
        self.assertEqual(operations, [('INSERT INTO', 'instance_list')])
        self.assertIn('ROLLBACK; RESIGNAL;', SQL)
        for table in INSTANCE_TABLES:
            self.assertIn(f'FROM {table} WHERE instance_id=30113', SQL)

    def test_original_kael_population(self):
        points = sorted(STOCK['spawn2'],key=lambda p:p['id'])
        self.assertEqual(len(points),243)
        encoded = '|'.join(':'.join(map(str,[p['id'],p['spawngroupID'],
            *(f"{p[k]:.6f}" for k in ('x','y','z','heading')),p['respawntime'],p['variance'],
            p['pathgrid'],p['_condition'],p['cond_value']])) for p in points)
        self.assertIn(hashlib.sha256(encoded.encode()).hexdigest(),SQL)
        entries = sorted(STOCK['spawnentry'],key=lambda e:e['npcID'])
        joined = [f"{p['id']}:{e['spawngroupID']}:{e['npcID']}:{e['chance']}:-1:-1:NULL:NULL"
                  for p in points for e in entries if p['spawngroupID']==e['spawngroupID']]
        self.assertEqual(len(joined),965)
        self.assertIn(hashlib.sha256('|'.join(joined).encode()).hexdigest(),SQL)

    @unittest.skipUnless(MYSQLD, 'requires MariaDB mysqld')
    def test_rehearse(self):
        # Bootstrap uses a line protocol. Prepare the same anonymous compound
        # statement without client-side DELIMITER commands.
        statement = SQL.split('DELIMITER //\n')[1].split('END //')[0] + 'END'
        raw = ' '.join(statement.splitlines()).encode()
        block = '\n'.join(["SET @s='';"] + [
            f'SET @s=CONCAT(@s,0x{raw[i:i+8000].hex()});' for i in range(0,len(raw),8000)
        ] + ['EXECUTE IMMEDIATE @s;'])
        with tempfile.TemporaryDirectory(prefix='velious-kael-') as tmp:
            def run(*lines, error=None):
                result = subprocess.run([MYSQLD, '--no-defaults','--bootstrap','--skip-networking',
                    '--console','--datadir='+tmp,'--tmpdir='+tmp,'--innodb-buffer-pool-size=16M',
                    '--innodb-log-file-size=8M'], cwd=tmp, input='\n'.join(lines)+'\n',
                    capture_output=True, text=True, errors='replace', timeout=120)
                log = (result.stderr+result.stdout)[-1600:]
                if error:
                    self.assertNotEqual(result.returncode,0)
                    self.assertIn(error,log)
                else:
                    self.assertEqual(result.returncode,0,log)

            use = 'USE velious_fixture;'
            run(*schema(), 'INSERT INTO zone_state_spawns VALUES(30113);',block,error='existing references')
            run(use,'DELETE FROM zone_state_spawns;','INSERT INTO respawn_times VALUES(30113);',
                block,error='existing references')
            run(use,'DELETE FROM respawn_times;','UPDATE spawn2 SET variance=variance+1 WHERE id=23517;',
                block,error='stock spawn drift')
            run(use,'UPDATE spawn2 SET variance=variance-1 WHERE id=23517;',
                'UPDATE spawnentry SET chance=chance-1 WHERE npcID=113000;',
                block,error='stock entry drift')
            run(use,'UPDATE spawnentry SET chance=chance+1 WHERE npcID=113000;',
                "INSERT INTO content_flags VALUES('nightcap_kael_stock_disabled',1);",
                block,error='Ashen Compact drift')
            run(use,'DELETE FROM content_flags;','UPDATE zone_points SET target_z=99 WHERE id=582;',
                block,error='Ashen Compact drift')
            run(use,'UPDATE zone_points SET target_z=124 WHERE id=582;',
                'UPDATE zone_points SET is_virtual=1 WHERE id=950;',block,error='Ashen Compact drift')
            run(use,'UPDATE zone_points SET is_virtual=0 WHERE id=950;',
                'CREATE TRIGGER bad_insert BEFORE INSERT ON instance_list FOR EACH ROW SET NEW.is_global=0;',
                block,error='reservation mismatch')
            out = Path(tmp)/'installed'
            # Success also demonstrates rollback after post-insert verification failed.
            run(use,'DROP TRIGGER bad_insert;',block,
                "SELECT id,zone,version,is_global,never_expires,notes FROM instance_list ORDER BY id "
                f"INTO OUTFILE '{out.as_posix()}';")
            self.assertEqual(out.read_text().splitlines(),[
                '101\t113\t0\t0\t0\tother run','30113\t113\t0\t1\t1\tnightcap-velious-kael'])
            run(use,block,error='reservation conflict')


if __name__=='__main__':
    unittest.main()
