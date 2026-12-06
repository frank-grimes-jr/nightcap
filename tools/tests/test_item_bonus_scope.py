import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import item_bonus_scope as scope


class BonusScopeTests(unittest.TestCase):
    def row(self, ident, name, **changes):
        return dict(dict(id=ident, Name=name, itemclass=0, slots=2, augtype=0), **changes)

    def test_stock_requires_exact_base_and_name(self):
        bases = {123: self.row(123, 'Guard Ring')}
        for offset, quality in scope.TIER_SUFFIXES[:3]:
            row = self.row(offset + 123, f'Guard Ring ({quality})')
            self.assertEqual(scope.classify(row, bases), 'stock-tier')
            self.assertEqual(scope.classify(row), 'outside')
            row['Name'] = row['Name'].lower()
            self.assertEqual(scope.classify(row, bases), 'outside')
        self.assertEqual(scope.classify(self.row(123, 'Guard Ring'), bases), 'outside')
        self.assertEqual(scope.classify(self.row(950123, 'Guard Ring (Ascended)'), bases), 'outside')

    def test_actual_augment_independent_of_name(self):
        row = self.row(123, 'Normal Gem'); row['augtype'] = 2097152; row['slots'] = 0
        self.assertEqual(scope.classify(row), 'augment')
        row['augtype'] = 0
        self.assertEqual(scope.classify(row), 'outside')

    def test_invalid_item_and_client_bounds(self):
        for change in ({'id': 0}, {'id': 1048576}, {'id': True}, {'itemclass': 1}):
            row = self.row(123, 'Gem'); row['augtype'] = 1; row.update(change)
            self.assertEqual(scope.classify(row), 'outside')

    def test_raw_dungeon_metadata_including_normal_exclusion(self):
        from dungeon_catalog import items
        for definition in items():
            row = definition['values']
            expected = ('authored-tier' if definition['quality'] != 'Normal'
                        and row['itemclass'] == 0 and row['slots'] > 0 else 'outside')
            self.assertEqual(scope.classify(row), expected, row['id'])

    def test_renamed_polished_rewards_and_drift(self):
        names = scope.authored_scaled()
        for ident in (961010, 961011, 961012, 961030, 961031, 961032):
            self.assertEqual(scope.classify(self.row(ident, names[ident])), 'authored-tier')
            with self.assertRaisesRegex(ValueError, 'identity drift'):
                scope.classify(self.row(ident, 'Forged Polished Reward'))
        names.clear()
        self.assertTrue(scope.authored_scaled())

    def test_lantern_grade_identity(self):
        from last_lantern_content import compile_items, FIRST_ARMOR
        for row in compile_items():
            grade = ((row['id'] - FIRST_ARMOR) % 32) // 8
            self.assertEqual(scope.classify(row), 'authored-tier' if grade else 'outside')

    def test_epics_require_authored_list_and_normal_base(self):
        sql = (ROOT / 'eq-solo-gm/scripts/tiered_loot_setup.sql').read_text()
        clause = re.search(r'CREATE TEMPORARY TABLE tge AS SELECT \* FROM items\s+WHERE id IN \(([^)]+)\)', sql)
        self.assertIsNotNone(clause)
        self.assertEqual(scope.EPIC_BASES, set(map(int, clause[1].split(','))))
        for base in (5532, 123):
            row = self.row(800000 + base, 'Epic (Ascended)')
            self.assertEqual(scope.classify(row, {base: self.row(base, 'Epic')}),
                             'stock-tier' if base == 5532 else 'outside')
            self.assertEqual(scope.classify(row), 'outside')

    def test_stock_base_must_be_equipment_and_not_excluded(self):
        target = self.row(200123, 'Ring (Polished)')
        for changes in ({'itemclass': 1}, {'slots': 0}, {'id': 124}):
            base = self.row(123, 'Ring'); base.update(changes)
            self.assertEqual(scope.classify(target, {123: base}), 'outside')
        for base_id in scope.NORMAL_TIER_EXCLUSIONS:
            for offset, quality in scope.TIER_SUFFIXES[:3]:
                self.assertEqual(scope.classify(self.row(offset+base_id, f'Epic ({quality})'),
                                 {base_id: self.row(base_id, 'Epic')}), 'outside')
        sql = (ROOT / 'eq-solo-gm/scripts/tiered_loot_setup.sql').read_text()
        clause = re.search(r'AND id NOT IN \(([^)]+)\)', sql)
        self.assertEqual(scope.NORMAL_TIER_EXCLUSIONS, set(map(int, clause[1].split(','))))

    def test_hunt_compiler_tiers_and_normal_exclusion(self):
        import json
        from zone_hunt import items
        catalog = json.loads((ROOT/'docs/releases/zone-loot-20261009/approved-catalog.json').read_text())
        upgraded = 0
        for definition in items(catalog):
            expected = ('augment' if definition['kind'] == 'Augment' else
                        'authored-tier' if definition['tier'] > 0 else 'outside')
            self.assertEqual(scope.classify(definition['values']), expected)
            upgraded += expected == 'authored-tier'
        self.assertEqual(upgraded, 168)


if __name__ == '__main__':
    unittest.main()
