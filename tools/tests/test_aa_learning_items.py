"""Exercise the actual AA item-click handler and its scoped storage operations."""
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT / 'server-mods/code'
ZONE = CODE / 'zone'


class LearningItems(unittest.TestCase):
    def test_native_study_gate(self):
        source = (ZONE / 'aa.cpp').read_text(encoding='utf-8')
        start = source.index('bool Client::TryLearnAAFromItem(')
        end = source.index('\n}', start) + 2
        fixture = Path(__file__).with_name('aa_learning_items_fixture.cpp').read_text()
        with tempfile.TemporaryDirectory(prefix='nightcap-study-', ignore_cleanup_errors=True) as temp:
            directory = Path(temp)
            (directory / 'test.cpp').write_text(fixture + '\n' + source[start:end])
            (directory / 'aa_learning_items.h').write_bytes((CODE / 'common/aa_learning_items.h').read_bytes())
            if os.name == 'nt':
                (directory / 'build.cmd').write_text(
                    '@echo off\ncall "C:/BuildTools/VC/Auxiliary/Build/vcvars64.bat" >nul || exit /b 1\n'
                    'cl /nologo /EHsc /std:c++17 test.cpp /Fe:test.exe\n')
                build = ['cmd', '/d', '/c', str(directory / 'build.cmd')]
                exe = directory / 'test.exe'
            else:
                exe = directory / 'test'
                build = ['c++', '-std=c++17', 'test.cpp', '-o', str(exe)]
            subprocess.run(build, cwd=temp, check=True)
            subprocess.run([str(exe)], cwd=temp, check=True)

    def test_transaction_and_packets(self):
        client = (ZONE / 'client.cpp').read_text(encoding='utf-8')
        txn = client[client.index('const bool studying ='):client.index('bool Client::Save(uint8')]
        sequence = ['START TRANSACTION', 'SELECT e_expended_aa_spent FROM character_data',
                    'NightcapLoot::StudyLearningItem', 'SELECT aa_id,aa_value,charges',
                    'REPLACE INTO character_alternate_abilities', 'UPDATE character_data SET aa_points',
                    'std::string("COMMIT")', 'm_earned_aa_ranks = std::move(earned)',
                    'DeleteItemInInventory(study_slot, 1, true, false)']
        offsets = [txn.index(s) for s in sequence]
        self.assertEqual(offsets, sorted(offsets))
        self.assertIn('QuarantineItemTransfer(', txn[txn.index('std::string("ROLLBACK")'):offsets[1]])
        packets = (ZONE / 'client_packet.cpp').read_text(encoding='utf-8')
        self.assertIn('TryLearnAAFromItem(', packets[packets.index('void Client::Handle_OP_ItemVerifyRequest('):])
        self.assertIn('NightcapAALearning::Find(', packets[packets.index('void Client::Handle_OP_CastSpell('):].split('\n}', 1)[0])
        inventory = (ZONE / 'advanced_loot_inventory.cpp').read_text(encoding='utf-8')
        lock = inventory.split('bool StudyLearningItem(', 1)[1].split('\n}', 1)[0]
        self.assertLess(lock.index('FOR UPDATE'), lock.index('!SameItem('))
        self.assertLess(lock.index('!SameItem('), lock.index('if (!tome->Expendable())'))
        self.assertIn('consumed.RowsAffected() == 1', lock)

    @unittest.skipUnless(os.environ.get('NIGHTCAP_ARMORY_DB_TESTS') == '1', 'isolated local PEQ fixture')
    def test_source_catalog_and_inventory_rollback(self):
        command = ['docker', 'exec', '-i', 'nightcap-classic-balance-db-20261204', 'mariadb',
                   '-uroot', '-NB', 'nightcap_classic_balance_20261204']
        tome_rows = re.findall(r'\{(\d+), (\d+), (\d+), (\d+)\}', (CODE / 'common/aa_learning_items.h').read_text())
        query = """
            SELECT i.id,i.scriptfileid,i.clickeffect,i.clicktype,i.clicklevel2,i.maxcharges,
                   a.id,a.grant_only,r.cost,i.classes,i.races FROM items i
            JOIN aa_ability a ON a.id={family} JOIN aa_ranks r ON r.id=a.first_rank_id+{ordinal}-1
            WHERE i.id={item};
        """
        # Only read catalog tables; every inventory and progress mutation is connection-local.
        sql = ''.join(query.format(item=item, family=family, ordinal=ordinal) for item, _, family, ordinal in tome_rows)
        sql += """
            CREATE TEMPORARY TABLE study_shape LIKE inventory;
            CREATE TEMPORARY TABLE inventory LIKE study_shape;
            CREATE TEMPORARY TABLE study_progress (id INT PRIMARY KEY, rank_no INT) ENGINE=InnoDB;
            INSERT INTO inventory(character_id,slot_id,item_id,charges) VALUES (7,23,37589,2),(7,24,98471,32767);
        """
        impl = (ZONE / 'advanced_loot_inventory.cpp').read_text(encoding='utf-8').split('bool StudyLearningItem(', 1)[1]
        remove = re.search(r'fmt::format\("(DELETE FROM inventory WHERE \{\})"', impl)[1].format('character_id=7 AND slot_id=23')
        take_one = re.search(r'fmt::format\("(UPDATE inventory SET charges=\{\} WHERE \{\})"', impl)[1].format(1, 'character_id=7 AND slot_id=23')
        for statement, finish in ((take_one, 'ROLLBACK'), (take_one, 'COMMIT'), (remove, 'ROLLBACK'), (remove, 'COMMIT')):
            sql += f"""
                START TRANSACTION;
                {statement};
                REPLACE INTO study_progress VALUES (7,1);
                {finish};
                SELECT COALESCE(SUM(IF(slot_id=23,charges,0)),0),MAX(IF(slot_id=24,charges,0)),
                       (SELECT COUNT(*) FROM study_progress) FROM inventory;
            """
        result = subprocess.run(command, input=sql, text=True, capture_output=True, check=True)
        data = [tuple(map(int, line.split('\t'))) for line in result.stdout.splitlines()]
        self.assertEqual(len(tome_rows), 12)
        for (item, script, family, ordinal), row in zip(tome_rows, data):
            book = family == '575'
            self.assertEqual(row[:4], (int(item), int(script), 11370, 1 if book else 3))
            self.assertGreaterEqual(row[4], 51)
            self.assertEqual(row[5:9], (-1 if book else 1, int(family), 1, 3 * int(ordinal) if book else 0))
            self.assertEqual(row[9:], (65535, 2048) if book else ((96, 32768) if item == '37373' else (8192, 65535)))
        self.assertEqual(data[len(tome_rows):], [(2,32767,0),(1,32767,1),(1,32767,1),(0,32767,1)])


if __name__ == '__main__':
    unittest.main()
