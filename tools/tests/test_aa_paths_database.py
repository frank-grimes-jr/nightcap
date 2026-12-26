"""Run MariaDB bootstrap in a fresh temporary directory, with no network or server defaults."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
DB = os.environ.get('NIGHTCAP_TEST_MYSQLD') or shutil.which('mariadbd') or shutil.which('mysqld')
if not DB and os.name == 'nt':
    DB = 'C:/Program Files/MariaDB 10.11/bin/mysqld.exe'


@unittest.skipUnless(DB and Path(DB).is_file(), 'set NIGHTCAP_TEST_MYSQLD to a local MariaDB binary')
class PathDatabase(unittest.TestCase):
    def test_schema_and_native_updates(self):
        zone = ROOT/'server-mods/code/zone'
        setup = (ROOT/'eq-solo-gm/scripts/multiclass_setup.sql').read_text(encoding='utf8')
        setup = re.search(r'CREATE TABLE IF NOT EXISTS character_multiclass .*?;',setup,re.S)[0]
        migration = (ROOT/'docs/ops/aa-paths/enable.sql').read_text(encoding='utf8')
        def native(name, prefix):
            source = (zone/name).read_text(encoding='utf8')
            return prefix + re.sub(
                r'"\s+"','',source.split('"'+prefix,1)[1].split('",',1)[0])
        enroll = native('aa.cpp','INSERT INTO character_multiclass (character_id,aa_class2')
        swap = native('client.cpp','UPDATE character_multiclass SET aa_class2=')
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            sql= f"""CREATE DATABASE trial;
USE trial;
{setup}
{migration}
INSERT IGNORE INTO character_multiclass(character_id,class2,class3) VALUES (1,2,12),(6,NULL,12);
{enroll.format(2,2,12)};
INSERT IGNORE INTO character_multiclass(character_id,aa_class2,aa_class3) VALUES (3,1,1),(4,12,0),(5,17,1),(2,3,4);
UPDATE IGNORE character_multiclass SET class2=7 WHERE character_id=2;
START TRANSACTION;
{swap.format(2,16,2,2,12)};
ROLLBACK;
{swap.format(2,9,2,2,12)};
{swap.format(3,12,2,2,12)};
SELECT character_id,COALESCE(class2,0),COALESCE(class3,0),aa_class2,aa_class3 INTO OUTFILE '{path.as_posix()}/rows' FROM character_multiclass ORDER BY character_id;
"""
            result=subprocess.run([DB,'--no-defaults','--bootstrap','--skip-networking',
                f'--datadir={tmp}',f'--tmpdir={tmp}','--innodb-buffer-pool-size=16M',
                '--innodb-log-file-size=8M'],cwd=tmp,input=sql,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr+result.stdout+
                             ''.join(log.read_text(errors='replace')[-1400:] for log in path.glob('*.err')))
            self.assertEqual((path/'rows').read_text().splitlines(),['2\t0\t0\t2\t9'])


if __name__ == '__main__':
    unittest.main()
