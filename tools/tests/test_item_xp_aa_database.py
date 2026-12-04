"""Native paid SQL on synthetic connection-local tables; never reads player rows."""
import os
from pathlib import Path
import subprocess
import tempfile
import time
import unittest
import test_free_trade as native


@unittest.skipUnless(os.environ.get('NIGHTCAP_ITEM_XP_AA_DB_TEST') == '1', 'explicit temporary-table DB test opt-in')
class PaidSQLDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.container = f'nightcap-aa-item-xp-test-{os.getpid()}'
        cls.image = 'mariadb@sha256:7f22313fc130a377a44999965bcb0a08dd5b21e8502824c1b864f792f9bc66ab'
        subprocess.run(['docker', 'run', '--pull', 'never', '--detach', '--rm', '--network', 'none',
            '--name', cls.container, '--label', 'nightcap.task=aa-item-experience',
            '-e', 'MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1', '-e', 'MARIADB_DATABASE=item_xp_test', cls.image],
            check=True, capture_output=True, text=True)
        cls.addClassCleanup(cls.cleanup_container)
        for _ in range(100):
            result = subprocess.run(['docker', 'exec', cls.container, 'mariadb', '-uroot',
                                     '-N', '-e', 'SELECT 1', 'item_xp_test'], capture_output=True, text=True)
            if result.returncode == 0:
                return
            time.sleep(0.3)
        raise AssertionError('Disposable MariaDB did not become ready')

    @classmethod
    def cleanup_container(cls):
        label = subprocess.check_output(['docker', 'inspect', '--format',
            '{{index .Config.Labels "nightcap.task"}}', cls.container], text=True).strip()
        if label != 'aa-item-experience':
            raise AssertionError('Refusing to stop a container without the task ownership label')
        subprocess.run(['docker', 'stop', cls.container], check=True, capture_output=True)

    def test_atomic_debit_upgrade_drift_replay_and_rollback(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'paid.sql'
            native.FreeTradeTests.compile_run(self, r'''
#include "common/item_xp_inventory.h"
#include <fstream>
int main() {
 NightcapBazaar::Row before={"7","21","1001","32767","123","1","2","3","4","5","6","1","","8","9","-10","42"};
 auto after=before;after[2]="201001";after[12]="6162";
 std::ofstream out(R"PATH(''' + path.as_posix() + r''')PATH");
 out<<NightcapItemXP::PaidUpdateSQL(before,after,3,10,2,123,456)<<";\n";
 out<<NightcapItemXP::PaidUpdateSQL(before,after,UINT32_MAX,0,0,123,456)<<";\n";
}
''')
            paid, max_wallet = path.read_text().splitlines()
        create = '''
CREATE TEMPORARY TABLE inventory (
 character_id INT UNSIGNED,slot_id INT UNSIGNED,item_id INT UNSIGNED,charges INT UNSIGNED,
 color INT UNSIGNED,augment_one INT UNSIGNED,augment_two INT UNSIGNED,augment_three INT UNSIGNED,
 augment_four INT UNSIGNED,augment_five INT UNSIGNED,augment_six INT UNSIGNED,instnodrop INT UNSIGNED,
 custom_data TEXT,ornament_icon INT UNSIGNED,ornament_idfile INT UNSIGNED,ornament_hero_model INT,
 guid BIGINT UNSIGNED,PRIMARY KEY(character_id,slot_id)) ENGINE=InnoDB;
CREATE TEMPORARY TABLE character_data (
 id INT UNSIGNED PRIMARY KEY,aa_points INT UNSIGNED,aa_points_spent INT UNSIGNED,
 e_expended_aa_spent INT UNSIGNED,aa_exp INT UNSIGNED,exp INT UNSIGNED{constraint}) ENGINE=InnoDB;
'''
        seed = '''DELETE FROM inventory;DELETE FROM character_data;
INSERT INTO inventory VALUES (7,21,1001,32767,123,1,2,3,4,5,6,1,'',8,9,-10,42);
INSERT INTO character_data VALUES (7,3,10,2,999999,400);
'''
        state = '''SELECT item_id,custom_data,guid,aa_points,aa_points_spent,e_expended_aa_spent,aa_exp,exp
 FROM inventory JOIN character_data ON id=character_id;'''
        readback = 'SELECT ROW_COUNT();' + state
        charged = '201001\tab\t42\t0\t13\t5\t123\t456'
        original = '1001\t\t42\t3\t10\t2\t999999\t400'
        cases = [
            ('spend three points then replay', paid + readback + paid + readback,
             ['2', charged, '0', charged]),
            ('saved augment drift', 'UPDATE inventory SET augment_six=7;' + paid + readback,
             ['0', original]),
            ('uncheckpointed session debit', 'UPDATE character_data SET aa_points=4;' + paid + readback,
             ['2', charged]),
            ('uncheckpointed session credit', 'UPDATE character_data SET aa_points=1;' + paid + readback,
             ['2', charged]),
            ('transaction rollback', 'START TRANSACTION;' + paid + 'SELECT ROW_COUNT();ROLLBACK;' + state,
             ['2', original]),
            ('late constraint failure', paid + state, [original]),
            ('expended counter drift', 'UPDATE character_data SET e_expended_aa_spent=3;' + paid + readback,
             ['0', '1001\t\t42\t3\t10\t3\t999999\t400']),
            ('spent counter drift', 'UPDATE character_data SET aa_points_spent=11;' + paid + readback,
             ['0', '1001\t\t42\t3\t11\t2\t999999\t400']),
            ('largest unsigned wallet',
             'UPDATE character_data SET aa_points=4294967295,aa_points_spent=0,e_expended_aa_spent=0;'
             + max_wallet + readback, ['2', '201001\tab\t42\t0\t4294967295\t4294967295\t123\t456']),
        ]
        for name, case, rows in cases:
            with self.subTest(name=name):
                # The actual paid statement fails on the character row after a legal seed.
                constraint = ',CONSTRAINT spent_cap CHECK(aa_points_spent<13)' if name == 'late constraint failure' else ''
                result = subprocess.run(['docker', 'exec', '-i', self.container,
                    'mariadb', '-uroot', '--force', '--batch', '--skip-column-names', 'item_xp_test'],
                    input=create.format(constraint=constraint)+seed+case, text=True, capture_output=True)
                self.assertEqual(result.stdout.splitlines(), rows, result.stderr)
                if constraint:
                    self.assertRegex(result.stderr, r'ERROR 4025 .*spent_cap')
                else:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertNotIn('ERROR', result.stderr)


if __name__ == '__main__':
    unittest.main()
