"""Run the native multiplier, weighted lottery, quest de-duplication and reward gates."""
from pathlib import Path
import unittest

import test_free_trade as native

FIXTURES = Path(__file__).parent / 'fixtures'


def program():
    src = (native.CODE/'zone/loot.cpp').read_text()
    loop = src[src.index('const uint32 global_loot_multiplier'):src.index('LogLootDetail(\n\t\t"Loaded [')]
    lottery = native.body(src, 'void NPC::AddLootDropTable(')
    return (FIXTURES/'kunark_dragons.cpp').read_text().replace('// INSERT LOOP', loop).replace(
        '// INSERT LOTTERY', lottery)


class DragonLoot(unittest.TestCase):
    compile_run = native.FreeTradeTests.compile_run

    def test_existing_single_roll_contract(self):
        self.compile_run((FIXTURES/'kunark_single_roll.cpp').read_text())

    def test_native_rolls(self):
        self.compile_run(program())
