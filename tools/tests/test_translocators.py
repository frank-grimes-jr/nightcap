"""Offline dock checks. The optional PEQ rehearsal only runs mysqld --bootstrap."""
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import translocators as docks

ROOT = Path(__file__).resolve().parents[2]
ASSETS = Path(os.getenv('NIGHTCAP_TEST_ASSETS', ROOT))
FIXTURE = ASSETS / 'artifacts/translocators-1226'
DB = os.getenv('NIGHTCAP_TEST_MYSQLD') or shutil.which('mysqld')
MAPS = ASSETS / 'akk-stack/server/maps/water'


def region(data, x, y, z):
    # WaterMapV1::BSPReturnRegionType uses Y, X, Z in the BSP tree.
    assert data[:14] == b'EQEMUWATER\x01\x00\x00\x00'
    index = 1
    while index:
        _, a, b, c, d, _, special, left, right = struct.unpack_from('<i4f4i', data, 18+36*(index-1))
        if not left and not right:
            return special
        distance = a*y + b*x + c*z + d
        index = left if distance > 0 else right if distance < 0 else 0
    return 0


def block(sql):
    # Bootstrap reads line-by-line without client DELIMITER processing.
    body = sql.split('DELIMITER //\n')[1].split('END //')[0]
    raw = (' '.join(body.splitlines())+' END').encode()
    return '\n'.join(["SET @q='';"] + [
        f"SET @q=CONCAT(@q,0x{raw[i:i+8000].hex()});" for i in range(0, len(raw), 8000)
    ] + ["EXECUTE IMMEDIATE @q;"])


class Docks(unittest.TestCase):
    def test_roster(self):
        rows = docks.rows()
        self.assertEqual([len(r) for r in rows.values()], [4, 4, 4])
        self.assertEqual({(s['zone'], e['npcID']) for s, e in zip(rows['spawn2'], rows['spawnentry'])},
                         {('oasis',37066), ('overthere',93157), ('firiona',84208), ('timorous',96070)})
        for s, e in zip(rows['spawn2'], rows['spawnentry']):
            self.assertEqual((s['version'], s['_condition'], e['chance']), (0, 0, 100))
            self.assertEqual(s['spawngroupID'], e['spawngroupID'])
            self.assertEqual((s['min_expansion'], e['min_expansion']), (1, 1))
            self.assertTrue((ROOT/'server-mods/quests'/s['zone']/f"{e['npcID']}.pl").is_file())
        self.assertNotIn('DELETE FROM', docks.generate())

    @unittest.skipUnless(MAPS.exists(), 'set NIGHTCAP_TEST_ASSETS to the workspace with zone maps')
    def test_dry_landings(self):
        # Check every arrival and actor, including existing Gethia and Deela.
        plugin = (ROOT/'server-mods/plugins/dock_translocators.pl').read_text()
        sites = {d[1]: (d[4], *d[5:8]) for d in docks.DOCKS}
        sites.update({68134: ('butcher',3180.6,851.88,11.66), 96071: ('timorous',-3254,-4535,17.5)})
        sites.update({34066: ('nro',-889.17,786.9,2.36), 110073: ('iceclad',374.63,5327.56,-15.27)})
        arrivals = re.findall(r"(\d+) => \[\d+, '[^']+',\s*([-\d.]+),\s*([-\d.]+),\s*([-\d.]+),", plugin)
        self.assertEqual({int(a[0]) for a in arrivals}, set(sites))
        for npc, x, y, z in arrivals:
            zone, nx, ny, nz = sites[int(npc)]
            water = (MAPS / (zone+'.wtr')).read_bytes()
            x, y, z = map(float, (x,y,z))
            # Ionie has water under the dock. Arrive on shore within hail range.
            radius = 50 if int(npc) == 34066 else 20
            self.assertLess((x-nx)**2 + (y-ny)**2 + (z-nz)**2, radius**2)
            for a,b,c in [(x,y,z), (nx,ny,nz)]:
                self.assertIn(region(water,a,b,c), (-1,0), (npc,a,b,c))

    @unittest.skipUnless(DB and (FIXTURE/'schema.sql').exists(), 'requires private definitions and MariaDB')
    def test_database(self):
        with tempfile.TemporaryDirectory(prefix='nc-docks-') as tmp:
            def run(*lines, error=None):
                result = subprocess.run([DB, '--no-defaults', '--bootstrap', '--skip-networking',
                    '--console', '--datadir='+tmp, '--tmpdir='+tmp, '--innodb-buffer-pool-size=16M',
                    '--innodb-log-file-size=8M'], cwd=tmp, input='\n'.join(lines)+'\n',
                    capture_output=True, text=True, errors='replace', timeout=70)
                log = result.stderr+result.stdout
                if error:
                    self.assertNotEqual(result.returncode, 0)
                    expected = error if error == 'reject_last' else 'Dock drift: '+error
                    self.assertIn(expected, log[-1600:])
                else:
                    self.assertEqual(result.returncode, 0, log[-1200:])

            ddl = (FIXTURE/'schema.sql').read_text()
            schema = [' '.join(s.splitlines()) for s in re.findall(r'CREATE TABLE .*?;', ddl, re.S)]
            self.assertEqual(len(schema), 8)
            stock = [' '.join((FIXTURE/f).read_text().split('INSERT INTO',1)[1].splitlines())
                     for f in ('npcs.sql', 'zones.sql')]
            use = 'USE docktest;'
            install, rollback = block(docks.generate()), block(docks.generate(True))
            run('CREATE DATABASE docktest;', use, *schema, *('INSERT INTO'+s for s in stock),
                "INSERT INTO spawnentry(spawngroupID,npcID,chance) VALUES (4,93157,100);",
                install, error='spawnentry')
            run(use, 'DELETE FROM spawnentry WHERE spawngroupID=4;',
                "INSERT INTO spawn2_disabled(spawn2_id,disabled) VALUES(9310104,1);",
                install, error='disabled spawn')
            run(use, "DELETE FROM spawn2_disabled WHERE spawn2_id=9310104;",
                "UPDATE npc_types SET name='#Translocator_breya' WHERE id=93157;",
                install, error='Breya')
            run(use, "UPDATE npc_types SET name='#Translocator_Breya' WHERE id=93157;",
                "ALTER TABLE spawn2 ADD CONSTRAINT reject_last CHECK(zone<>'timorous');",
                install, error='reject_last')
            # The failed fourth insertion must have rolled back all three tables.
            run(use, "ALTER TABLE spawn2 DROP CONSTRAINT reject_last;", install)
            run(use, install, error='spawngroup')
            run(use, "UPDATE spawn2 SET heading=0 WHERE id=9310101;", rollback, error='spawn2 row')
            state = ('INSERT INTO zone_state_spawns(zone_id,instance_id,is_corpse,npc_id,spawn2_id,'
                     'spawngroup_id,x,y,z,heading,respawn_time,variance) VALUES ')
            run(use, "UPDATE spawn2 SET heading=128 WHERE id=9310101;",
                state+'(37,1,0,37066,9310101,9310101,0,0,0,0,640,0);', rollback, error='foreign state')
            run(use, "UPDATE zone_state_spawns SET instance_id=0,is_corpse=1;", rollback, error='foreign state')
            path = Path(tmp).as_posix()+'/retained'
            run(use, "UPDATE zone_state_spawns SET is_corpse=0;",
                state+'(37,0,1,123,456,789,0,0,0,0,640,0);', rollback,
                "SELECT (SELECT COUNT(*) FROM npc_types),(SELECT COUNT(*) FROM zone_state_spawns "
                "WHERE npc_id=123 AND is_corpse=1),(SELECT COUNT(*) FROM spawn2) INTO OUTFILE '"+path+"';",
                install)
            self.assertEqual(Path(path).read_text().strip(), '6\t1\t0')


if __name__ == '__main__':
    unittest.main()
