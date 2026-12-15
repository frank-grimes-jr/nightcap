import copy
import unittest

from augment_controls import verify_equipment


class NativeEquipmentVerificationTests(unittest.TestCase):
    def setUp(self):
        self.inputs = {'builds': [{'profile': 'test', 'tier': 'test', 'equipment': [
            {'slot': 2, 'id': 601549, 'augments': [{'socket': 0, 'id': 651903}]}]}]}
        self.report = {'builds': [{'profile': 'test', 'tier': 'test', 'equipped_items': [
            {'slot': 2, 'id': 601549, 'augments': [{'socket': 0, 'id': 651903}],
             'required_level': 20, 'recommended_level': 0}]}]}

    def test_inventory_verification_does_not_require_display_metadata(self):
        verify_equipment(self.inputs, self.report)

    def test_same_id_different_grip_and_shield(self):
        wanted = self.inputs['builds'][0]['equipment']
        actual = self.report['builds'][0]['equipped_items']
        wanted.extend([{'slot': 13, 'id': 611050, 'grip1': True}, {'slot': 14, 'id': 611552}])
        actual.extend([{'slot': 13, 'id': 611050}, {'slot': 14, 'id': 611552, 'item_type': 8}])
        with self.assertRaisesRegex(ValueError, 'grip'):
            verify_equipment(self.inputs, self.report)
        actual[1]['item_type'] = 0
        verify_equipment(self.inputs, self.report)
        del wanted[1]['grip1']
        for kind in (1, 4, 35):
            actual[1]['item_type'] = kind
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, 'shield'):
                verify_equipment(self.inputs, self.report)
        wanted.pop()
        actual.pop()
        verify_equipment(self.inputs, self.report)

    def test_missing_replaced_or_repositioned_augment_is_rejected(self):
        for augments in ([], [{'socket': 0, 'id': 679626}], [{'socket': 1, 'id': 651903}]):
            changed = copy.deepcopy(self.report)
            changed['builds'][0]['equipped_items'][0]['augments'] = augments
            with self.subTest(augments=augments), self.assertRaises(ValueError):
                verify_equipment(self.inputs, changed)

    def test_duplicate_or_missing_build_is_rejected(self):
        for builds in ([], self.report['builds']*2):
            with self.subTest(builds=builds), self.assertRaises(ValueError):
                verify_equipment(self.inputs, {'builds': builds})


if __name__ == '__main__':
    unittest.main()
