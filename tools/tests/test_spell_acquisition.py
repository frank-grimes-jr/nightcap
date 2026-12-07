import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_spell_acquisition import CLASSES, ROOT, verify


class SpellAcquisition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = (ROOT / 'server-mods/code/common/spell_class_catalog.h').read_text()

    def setUp(self):
        self.data = dict(spells=[dict(id=200, name='Minor Healing')],
            scrolls=[dict(id=900200, scrolleffect=200, itemtype=20, classes=65535)],
            merchants=[], npcs=[], spawnentry=[], spawn2=[])
        self.matrix = [dict(class_name=c, id=200) for c in CLASSES]
        levels = [255, 1, 6, 8, 255, 1, 255, 255, 255, 1, 255, 255, 255, 255, 6, 255]
        self.stock = dict(stock=[dict(item_id=900200, spell_id=200, original_class_levels=levels)])
        self.policy = dict(expansion=0, max_level=50,
            merchants=[dict(merchant_id=m) for m in range(99300, 99316)])
        self.era = dict(expansion=0, max_level=50)
        self.context = dict(zones=[dict(id=104, short_name='ecommons', version=0, ruleset=0,
            min_status=0, min_level=0, max_level=255, expansion=0, min_expansion=-1,
            max_expansion=-1, content_flags=None, content_flags_disabled=None, flag_needed='')],
            rules=[dict(ruleset_id=1, rule_name='Expansion:CurrentExpansion', rule_value='0'),
                   dict(ruleset_id=1, rule_name='Character:MaxLevel', rule_value='50')])
        for c in (2, 3, 4, 6, 10, 15):
            gates = dict(min_expansion=-1, max_expansion=-1, content_flags=None, content_flags_disabled=None)
            self.data['merchants'].append(dict(gates, merchantid=99299+c, item=900200,
                slot=1, min_status=0, max_status=255, probability=100, bucket_name='',
                level_required=0, faction_required=-100, classes_required=65535))
            self.data['npcs'].append(dict(id=c, merchant_id=99299+c, **{'class': 41}))
            self.data['spawnentry'].append(dict(gates, npcID=c, spawngroupID=c, chance=100,
                min_time=0, max_time=0, condition_value_filter=1))
            self.data['spawn2'].append(dict(gates, id=c, spawngroupID=c, version=0,
                _condition=0, cond_value=1, zone='ecommons'))

    def run_check(self, data=None):
        return verify(data or self.data, self.catalog, self.matrix, self.stock, self.policy, self.era, self.context)

    def test_high_id_scroll_and_all_eligible_classes(self):
        result = self.run_check()
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['checked_class_item_pairs'], 6)
        self.assertEqual(result['thj_class_spell_pairs'], 6)
        self.assertEqual({r['scroll'] for r in result['rows']}, {900200})

    def test_restricted_listings_are_not_availability(self):
        for field, value in [('min_expansion', 1), ('max_expansion', -2), ('content_flags', 'future'),
                ('content_flags_disabled', 'classic'), ('min_status', 80), ('max_status', -1),
                ('probability', 50), ('bucket_name', 'quest'), ('classes_required', 1),
                ('level_required', 51), ('faction_required', 0)]:
            data = copy.deepcopy(self.data)
            data['merchants'][0][field] = value
            with self.subTest(field=field):
                self.assertEqual(self.run_check(data)['status'], 'REVIEW')

    def test_restricted_and_random_spawns(self):
        cases = [('spawn2', '_condition', 1), ('spawn2', 'min_expansion', 1),
            ('spawn2', 'content_flags', 'quest'), ('spawn2', 'zone', 'poknowledge'),
            ('spawn2', 'version', 1), ('spawnentry', 'chance', 50),
            ('spawnentry', 'min_time', 1), ('spawnentry', 'max_time', 1),
            ('spawnentry', 'min_expansion', 1), ('spawnentry', 'condition_value_filter', 2),
            ('npcs', 'class', 1)]
        for table, field, value in cases:
            data = copy.deepcopy(self.data)
            data[table][0][field] = value
            with self.subTest(table=table, field=field):
                self.assertEqual(self.run_check(data)['status'], 'REVIEW')

    def test_competing_nonmerchant_spawn_is_not_unconditional(self):
        alternative = dict(self.data['spawnentry'][0], npcID=999999)
        self.data['spawnentry'].append(alternative)
        self.assertEqual(self.run_check()['status'], 'REVIEW')

    def test_scroll_class_type_and_spell_identity(self):
        for field, value in [('classes', 1), ('itemtype', 0), ('scrolleffect', 201)]:
            data = copy.deepcopy(self.data)
            data['scrolls'][0][field] = value
            with self.subTest(field=field):
                self.assertEqual(self.run_check(data)['status'], 'REVIEW')

    def test_missing_approved_listing_is_not_silently_skipped(self):
        self.data['merchants'].pop(0)
        result = self.run_check()
        self.assertEqual(result['status'], 'REVIEW')
        self.assertEqual(result['checked_class_item_pairs'], 6)

    def test_capture_incompleteness_fails_closed(self):
        for table in self.data:
            data = copy.deepcopy(self.data)
            del data[table]
            with self.subTest(table=table), self.assertRaises(ValueError):
                self.run_check(data)
        for table, field in [('merchants', 'bucket_name'), ('spawnentry', 'condition_value_filter')]:
            data = copy.deepcopy(self.data)
            del data[table][0][field]
            with self.subTest(table=table, field=field), self.assertRaises(ValueError):
                self.run_check(data)

    def test_invalid_numeric_fields_and_duplicate_ids(self):
        self.data['scrolls'][0]['classes'] = '65535'
        with self.assertRaises(ValueError):
            self.run_check()
        self.data['scrolls'][0]['classes'] = 65535
        self.data['scrolls'].append(self.data['scrolls'][0].copy())
        with self.assertRaises(ValueError):
            self.run_check()

    def test_policy_era_and_original_level_drift(self):
        self.era['expansion'] = 1
        with self.assertRaises(ValueError):
            self.run_check()
        self.era['expansion'] = 0
        self.stock['stock'][0]['original_class_levels'][1] = 2
        with self.assertRaises(ValueError):
            self.run_check()

    def test_incomplete_catalog_and_class_matrix(self):
        with self.assertRaises(ValueError):
            verify(self.data, '{200, {1,1}}', self.matrix, self.stock, self.policy, self.era, self.context)
        self.matrix.pop()
        with self.assertRaises(ValueError):
            self.run_check()

    def test_locked_zone_and_actual_rules(self):
        for field, value in [('min_status', 80), ('flag_needed', 'key'), ('min_level', 10),
                ('max_level', 20), ('min_expansion', 1), ('content_flags', 'future')]:
            before = self.context['zones'][0][field]
            self.context['zones'][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.run_check()
            self.context['zones'][0][field] = before
        self.context['zones'][0]['ruleset'] = 10
        self.context['rules'].append(dict(ruleset_id=10, rule_name='Character:MaxLevel', rule_value='68'))
        with self.assertRaises(ValueError):
            self.run_check()


if __name__ == '__main__':
    unittest.main()
