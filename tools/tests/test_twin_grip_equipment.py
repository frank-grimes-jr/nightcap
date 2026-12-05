"""Exercise the player command policy and its inventory-row transition."""
import json
import os
import re
import sqlite3
import subprocess
import unittest

import test_free_trade as native


class TwinGripEquipment(unittest.TestCase):
    compile_run = native.FreeTradeTests.compile_run
    inventory = (native.CODE / 'zone/inventory.cpp').read_text(encoding='utf-8')

    def format_sql(self, marker):
        move = native.body(self.inventory, 'bool Client::MoveTwinGripWeapon(')
        literals = re.search(re.escape(marker) + r'\s*((?:"[^"]+"\s*)+),', move)[1]
        return ''.join(json.loads(s) for s in re.findall(r'"[^"]+"', literals))

    def test_command_and_reconciliation(self):
        methods = ['bool Client::CanUseTwinGripWeapon(', 'void Client::ToggleBerserkerTwinGrip(',
                   'void Client::ReconcileBerserkerTwinGrip(', 'bool Client::HasTwinGripRecoverySpace(']
        self.compile_run((native.ROOT / 'tools/tests/fixtures/twin_grip_equipment.cpp').read_text().replace(
            '// PRODUCTION_METHODS', '\n'.join(native.body(self.inventory, m) for m in methods)))

    def test_saved_instance_move(self):
        move = native.body(self.inventory, 'bool Client::MoveTwinGripWeapon(')
        sql = self.format_sql('const auto sql = fmt::format(').format('', '?', '?', '', '?', '?', '?', '?', '?')
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.create_function('GREATEST', 2, max)
        db.execute('CREATE TABLE inventory (character_id,slot_id,item_id,guid,charges,instnodrop,custom_data,'
                   'augment_one,ornament_icon, UNIQUE(character_id,slot_id))')
        weapon = (42, 23, 5504, 101, 32767, 0, 'training^progress^', 1234, 5432)
        db.execute('INSERT INTO inventory VALUES (?,?,?,?,?,?,?,?,?)', weapon)
        def move_to(to, bind, start=23, guid=101):
            return db.execute(sql, (to, bind, 42, start, 5504, guid, 32767)).rowcount
        self.assertEqual(move_to(14, 1, guid=999), 0)
        db.execute('INSERT INTO inventory VALUES (42,14,123,9,1,0,"",0,0)')
        with self.assertRaises(sqlite3.IntegrityError):
            move_to(14, 1)
        self.assertEqual(db.execute('SELECT * FROM inventory WHERE slot_id=23').fetchone(), weapon)
        db.execute('DELETE FROM inventory WHERE slot_id=14')
        self.assertEqual(move_to(14, 1), 1)
        self.assertEqual(move_to(14, 1), 0)
        self.assertEqual(move_to(23, 0, start=14), 1)
        self.assertEqual(db.execute('SELECT * FROM inventory').fetchall(), [(*weapon[:5], 1, *weapon[6:])])
        self.assertLess(move.index('!result.RowsAffected()'), move.index('m_inv.PopItem('))
        self.assertIn('QueryDatabase(sql, false)', move)

    @unittest.skipUnless(os.environ.get('NIGHTCAP_TWIN_GRIP_TEST_DB'), 'requires a disposable PEQ container')
    def test_mariadb_inventory_and_evolution(self):
        template = self.format_sql('const auto sql = fmt::format(')
        join = self.format_sql('const auto evolution = evolving ? fmt::format(').format(81)
        equipped = re.search(r'evolving \? fmt::format\("(, e\.equipped=\{\})", int\(equip\)\)', self.inventory)[1]
        def move(start, to, bind, evolving):
            return template.format(join if evolving else '', to, bind,
                                   equipped.format(int(to == 14)) if evolving else '', 42, start, 5504, 101, 32767)
        equip = move(23, 14, 1, True)
        unequip = move(14, 23, 0, True)
        ordinary = move(23, 14, 1, False)
        def mariadb(statements):
            result = subprocess.run(
                ['docker', 'exec', '-i', os.environ['NIGHTCAP_TWIN_GRIP_TEST_DB'], 'sh', '-c',
                 'MYSQL_PWD="${MARIADB_ROOT_PASSWORD:-$MYSQL_ROOT_PASSWORD}" exec mariadb -uroot -BN peq'],
                input=statements, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout.splitlines()
        # Mirror the real schema into connection-local tables with the same names.
        schema = mariadb('SHOW CREATE TABLE inventory; SHOW CREATE TABLE character_evolving_items;')
        definitions = []
        for name, row in zip(('inventory', 'character_evolving_items'), schema, strict=True):
            prefix = f'{name}\tCREATE TABLE `{name}`'
            self.assertTrue(row.startswith(prefix))
            definitions.append(f'CREATE TEMPORARY TABLE `{name}`' + row[len(prefix):].replace('\\n', '\n') + ';')
        sql = f"""
INSERT INTO inventory (character_id,slot_id,item_id,guid,charges,augment_one,ornament_icon,custom_data)
VALUES (42,23,5504,101,32767,1234,5432,'training^progress^'), (42,14,123,9,1,0,0,'');
INSERT INTO character_evolving_items (id,character_id,item_id,equipped,current_amount)
VALUES (81,42,5504,0,99);
DELIMITER |
BEGIN NOT ATOMIC
  DECLARE occupied BOOL DEFAULT FALSE;
  BEGIN DECLARE CONTINUE HANDLER FOR 1062 SET occupied=TRUE;
    {equip};
  END;
  SELECT occupied;
END|
DELIMITER ;
SELECT COUNT(*)=1 FROM character_evolving_items WHERE id=81 AND equipped=0;
SELECT COUNT(*)=1 FROM inventory WHERE slot_id=23 AND instnodrop=0;
DELETE FROM inventory WHERE slot_id=14;
{equip.replace('e.id=81', 'e.id=82')};
SELECT ROW_COUNT()=0;
{equip};
SELECT ROW_COUNT()=2;
SELECT COUNT(*)=1 FROM inventory WHERE slot_id=14 AND guid=101 AND instnodrop=1;
SELECT COUNT(*)=1 FROM character_evolving_items WHERE id=81 AND equipped=1 AND current_amount=99;
{equip};
SELECT ROW_COUNT()=0;
{unequip};
SELECT ROW_COUNT()=2;
SELECT COUNT(*)=1 FROM inventory WHERE slot_id=23 AND charges=32767 AND augment_one=1234 AND ornament_icon=5432
 AND custom_data='training^progress^' AND instnodrop=1;
SELECT COUNT(*)=1 FROM character_evolving_items WHERE id=81 AND equipped=0 AND current_amount=99;
{ordinary};
SELECT ROW_COUNT()=1;
"""
        self.assertEqual(mariadb('\n'.join(definitions) + '\n' + sql), ['1'] * 12)

    def test_inventory_entry_points(self):
        load = native.body(self.inventory, 'void Client::MoveSlotNotAllowed(')
        self.assertLess(load.index('ReconcileBerserkerTwinGrip('), load.index('m_inv.PopItem('))
        bandolier = native.body(self.inventory, 'void Client::SetBandolier(')
        self.assertLess(bandolier.index('requested->IsType2HWeapon()'), bandolier.index('m_inv.PopItem('))
        swap = native.body(self.inventory, 'bool Client::SwapItem(')
        self.assertLess(swap.index('!CanUseTwinGripWeapon(main)'), swap.index('src_inst->SetAttuned(true)'))
