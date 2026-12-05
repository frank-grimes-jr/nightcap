"""Exercise the native ring entry points with isolated player/inventory doubles."""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
ZONE = ROOT / 'server-mods' / 'code' / 'zone'


def method(source, signature):
    start = source.index(signature)
    end = source.index('\n}', start) + 2
    return source[start:end] + '\n'


class DimensionalArmory(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('NIGHTCAP_ARMORY_DB_TESTS') == '1', 'isolated MariaDB fixture')
    def test_guarded_ring_install(self):
        sql = (ROOT / 'server-mods/sql/2026-12-05-dimensional-armory.sql').read_text()
        command = ['docker', 'exec', '-i', 'nightcap-classic-balance-db-20261204', 'mariadb',
                   '-uroot', '-NB', 'nightcap_classic_balance_20261204']
        # The real items table supplies only its schema. Every write uses a connection-local shadow.
        temporary = 'CREATE TEMPORARY TABLE armory_shape LIKE items; CREATE TEMPORARY TABLE items LIKE armory_shape;\n'
        query = 'SELECT id,Name,nopet,clicktype,clickeffect,clicklevel2,maxcharges FROM items;'
        valid = subprocess.run(command, input=temporary + sql + '\n' + sql + '\n' + query,
                               text=True, capture_output=True, check=True)
        self.assertEqual(valid.stdout.strip(), '990055\tDimensional Armory Ring\t1\t1\t305\t50\t-1')
        drift = subprocess.run(command, input=temporary + sql + '\nUPDATE items SET hp=1 WHERE id=990055;\n' + sql,
                               text=True, capture_output=True)
        self.assertNotEqual(drift.returncode, 0)
        self.assertIn('Dimensional Armory Ring item ID collision or definition drift', drift.stderr)

    def test_native_access_summon_and_slot_requests(self):
        source = (ZONE / 'client_pet_armor.cpp').read_text()
        definitions = ''.join(method(source, signature) for signature in (
            'bool Client::CanAccessDimensionalArmory()',
            'bool Client::SummonDimensionalArmoryRing()',
            'void Client::UseDimensionalArmorySlot(',
        ))
        fixture = (Path(__file__).parent / 'dimensional_armory_fixture.cpp').read_text()
        with tempfile.TemporaryDirectory(prefix='nightcap-armory-', ignore_cleanup_errors=True) as temp:
            directory = Path(temp)
            (directory / 'test.cpp').write_text(fixture + '\n' + definitions)
            target = directory / ('test.exe' if os.name == 'nt' else 'test')
            if os.name == 'nt':
                (directory / 'build.cmd').write_text(
                    '@echo off\ncall "C:/BuildTools/VC/Auxiliary/Build/vcvars64.bat" >nul || exit /b 1\n'
                    'cl /nologo /EHsc /std:c++17 test.cpp /Fe:test.exe\n')
                compile_command = ['cmd', '/d', '/c', str(directory / 'build.cmd')]
            else:
                compile_command = ['c++', '-std=c++17', 'test.cpp', '-o', str(target)]
            subprocess.run(compile_command, cwd=directory, check=True)
            subprocess.run([str(target)], cwd=directory, check=True)

    def test_both_item_paths_and_shared_inventory_transaction(self):
        packet = (ZONE / 'client_packet.cpp').read_text(encoding='utf-8')
        verify = method(packet, 'void Client::Handle_OP_ItemVerifyRequest(')
        cast = method(packet, 'void Client::Handle_OP_CastSpell(')
        self.assertLess(verify.index('slot_id > 32767'), verify.index('OpenDimensionalArmory('))
        self.assertLess(verify.index('OpenDimensionalArmory('), verify.index('CastSpell(item->Click.Effect'))
        self.assertIn('grip_item->GetID() == NightcapPetArmor::DimensionalRingID', cast)
        self.assertLess(cast.index('DimensionalRingID'), cast.index('CastSpell(item->Click.Effect'))
        source = (ZONE / 'client_pet_armor.cpp').read_text()
        open_ring = method(source, 'void Client::OpenDimensionalArmory(')
        self.assertIn('m_inv.SupportsClickCasting(ring_slot)', open_ring)
        self.assertIn('ring->GetID() != NightcapPetArmor::DimensionalRingID', open_ring)
        self.assertIn('m_pet_armor[Class::Magician]', open_ring)
        self.assertIn('Saylink::Silent(', open_ring)
        ordinary = method(source, 'void Client::HandlePetArmor(')
        self.assertIn('static_cast<uint8>(index), false)', ordinary)
        transfer = method(source, 'void Client::ManagePetArmorSlot(')
        self.assertIn('!pet && !dimensional_armory', transfer)
        self.assertIn('NightcapPetArmor::CanEquip(', transfer)
        self.assertLess(transfer.index('NightcapPetArmor::Transfer('), transfer.index('DeleteItemInInventory('))


if __name__ == '__main__':
    unittest.main()
