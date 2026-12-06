"""Exercise normal Twin Grip inventory moves, recovery, and saved instance transitions."""
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import tempfile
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

    def drag_sql(self):
        if hasattr(type(self), 'drag_statements'):
            return type(self).drag_statements
        source = (native.ROOT / 'tools/tests/fixtures/twin_grip_swap.cpp').read_text()
        methods = self.inventory[self.inventory.index('namespace {\nstruct TwinGripMove'):
                                 self.inventory.index('// Command fallback and AA-loss reconciliation')]
        methods += native.body(self.inventory, 'bool Client::CanUseTwinGripWeapon(')
        methods += native.body(self.inventory, 'int16 Client::FindLootEquipSlot(')
        swap = native.body(self.inventory, 'bool Client::SwapItem(')
        hand_check = swap[swap.index('const auto primary = EQ::invslot::slotPrimary;'):
                          swap.index('if (is_shared_bank(src_slot_check) != is_shared_bank(dst_slot_check))')]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'moves.sql'
            self.compile_run(source.replace('// PRODUCTION_METHODS', methods).replace(
                '// HAND_VALIDATION', hand_check).replace('SQL_OUTPUT', str(path)))
            type(self).drag_statements = path.read_text().splitlines()
            return type(self).drag_statements

    def test_normal_drag_and_queue(self):
        self.assertEqual(len(self.drag_sql()), 3)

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
            self.assertEqual(result.returncode, 0, result.stderr + '\n' + result.stdout[-512:])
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

        # Execute the exact release SQL emitted by the native moves, including
        # packet-level transactions, a stale destination and a missing evolution.
        place, replace, promote = self.drag_sql()
        def refuses(statement):
            return f"""
DELIMITER |
BEGIN NOT ATOMIC
 DECLARE rejected BOOL DEFAULT FALSE;
 BEGIN DECLARE CONTINUE HANDLER FOR SQLEXCEPTION SET rejected=TRUE;
 {statement};
 END;
 SELECT rejected;
END|
DELIMITER ;
"""

        def run(statement):
            return f'\nDELIMITER |\n{statement}|\nDELIMITER ;\n'

        scenario = f"""
INSERT INTO inventory(character_id,slot_id,item_id,guid,charges,augment_one,ornament_icon,custom_data) VALUES
(42,13,5504,101,32767,0,0,''),(42,33,5505,102,32767,1234,5432,'training^progress^'),
(42,332,5507,104,32767,0,0,''),(42,14,999,7,1,0,0,'');
INSERT INTO character_evolving_items(id,character_id,item_id,equipped,current_amount) VALUES(81,42,5505,0,99);
START TRANSACTION;
{refuses(place)}
SELECT @@in_transaction=1 AND COUNT(*)=1 FROM inventory WHERE slot_id=33 AND guid=102 AND instnodrop=0;
DELETE FROM inventory WHERE slot_id=14;
{refuses(place.replace('id=81 AND item_id=', 'id=82 AND item_id='))}
SELECT COUNT(*)=1 FROM inventory WHERE slot_id=332 AND guid=104;
{run(place)}
SELECT @@in_transaction=1 AND COUNT(*)=1 FROM inventory WHERE slot_id=14 AND guid=102 AND instnodrop=1;
SELECT COUNT(*)=1 FROM inventory WHERE slot_id=33 AND guid=104;
SELECT COUNT(*)=1 FROM character_evolving_items WHERE id=81 AND equipped=1 AND current_amount=99;
COMMIT;
UPDATE inventory SET slot_id=25 WHERE slot_id=33;
INSERT INTO inventory(character_id,slot_id,item_id,guid,charges) VALUES(42,33,5506,103,32767);
{run(replace)}
SELECT @@in_transaction=0 AND COUNT(*)=1 FROM inventory WHERE slot_id=33 AND guid=102 AND instnodrop=1
 AND augment_one=1234 AND ornament_icon=5432 AND custom_data='training^progress^';
SELECT COUNT(*)=1 FROM inventory WHERE slot_id=14 AND guid=103;
SELECT COUNT(*)=1 FROM character_evolving_items WHERE id=81 AND equipped=0 AND current_amount=99;
UPDATE inventory SET slot_id=26 WHERE slot_id=13;
UPDATE inventory SET slot_id=13 WHERE slot_id=33;
UPDATE character_evolving_items SET equipped=1 WHERE id=81;
{run(promote)}
SELECT COUNT(*)=1 FROM inventory WHERE slot_id=33 AND guid=102;
SELECT COUNT(*)=1 FROM inventory WHERE slot_id=13 AND guid=103;
SELECT COUNT(*)=0 FROM inventory WHERE slot_id=14 OR slot_id>=10000;
SELECT COUNT(*)=1 FROM character_evolving_items WHERE id=81 AND equipped=0 AND current_amount=99;
SELECT COUNT(*)=4 FROM inventory;
"""
        self.assertEqual(mariadb('\n'.join(definitions) + '\n' + scenario), ['1'] * 15)

    def test_inventory_entry_points(self):
        load = native.body(self.inventory, 'void Client::MoveSlotNotAllowed(')
        self.assertLess(load.index('ReconcileBerserkerTwinGrip('), load.index('m_inv.PopItem('))
        bandolier = native.body(self.inventory, 'void Client::SetBandolier(')
        self.assertLess(bandolier.index('requested->IsType2HWeapon()'), bandolier.index('m_inv.PopItem('))
        swap = native.body(self.inventory, 'bool Client::SwapItem(')
        self.assertLess(swap.index('!CanUseTwinGripWeapon(main)'), swap.index('src_inst->SetAttuned(true)'))
        packets = (native.CODE / 'zone/client_packet.cpp').read_text(encoding='utf-8', errors='replace')
        single = native.body(packets, 'void Client::Handle_OP_MoveItem(')
        self.assertLess(single.index('SwapItem(mi)'), single.index('database.TransactionRollback()'))
        self.assertLess(single.index('database.TransactionRollback()'), single.index('CharacterEvolvingItemsRepository::UpdateOne'))
        self.assertIn('!database.QueryDatabase(std::string("COMMIT"), false).Success()', single)
        multi = native.body(packets, 'void Client::Handle_OP_MoveMultipleItems(')
        self.assertLess(multi.index('!m_pet_armor_transfer_valid'), multi.index('SwapItemResync(mi)'))
