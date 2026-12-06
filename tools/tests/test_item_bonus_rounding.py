import copy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import item_stat_rounding as old
import item_bonus_rounding as policy


class BonusRoundingTests(unittest.TestCase):
    def item(self, **extra):
        row = dict.fromkeys(old.FIELDS, 0)
        row.update(id=1234, Name='Example', itemclass=0, slots=2, augtype=0,
                   hp=111, mana=23, healamt=11, spelldmg=7, ac=13,
                   astr=7, asta=13, heroic_wis=1, heroic_mr=8,
                   damage=13, delay=27, focuseffect=555, haste=13)
        row.update(extra)
        return row

    def test_only_four_fields_change_in_every_included_scope(self):
        for scope in ('augment', 'stock-tier', 'authored-tier'):
            row = self.item()
            with self.subTest(scope=scope), patch.object(policy, 'classify', return_value=scope):
                result = policy.apply(row)
                self.assertEqual([result[f] for f in ('hp','mana','healamt','spelldmg')], [115,25,15,10])
                self.assertEqual({k:v for k,v in result.items() if k not in policy.FIELDS},
                                 {k:v for k,v in row.items() if k not in policy.FIELDS})
                self.assertEqual(policy.apply(result), result)
                self.assertEqual(row['hp'], 111)

    def test_normal_definition_retains_all_original_values(self):
        with patch.object(policy, 'classify', return_value='outside'):
            row = self.item()
            self.assertEqual(policy.apply(row), row)
            self.assertEqual(policy.correction(row, old.apply(row)), row)

    def test_correction_restores_exact_attributes_and_preserves_current_metadata(self):
        original = self.item()
        current = old.apply(original)
        current['unrelated_metadata'] = 'retained'
        with patch.object(policy, 'classify', return_value='augment'):
            result = policy.correction(original, current)
            for field in policy.RESTORED_FIELDS:
                self.assertEqual(result[field], original[field])
            self.assertEqual(result['unrelated_metadata'], 'retained')
            self.assertEqual(policy.correction(original, result), result)

    def test_partial_or_later_stat_edits_are_not_silently_overwritten(self):
        original = self.item()
        for field,value in (('hp',999), ('astr',8), ('heroic_wis',2)):
            current = old.apply(original)
            current[field] = value
            with self.subTest(field=field), patch.object(policy, 'classify', return_value='augment'):
                with self.assertRaises(ValueError): policy.correction(original,current)

    def test_missing_vectors_and_identity_drift_refuse(self):
        original = self.item()
        for key in ('id','Name','itemclass','slots','augtype'):
            current = old.apply(original)
            current[key] = 'changed'
            with self.subTest(key=key), self.assertRaises(ValueError): policy.correction(original,current)
        current = old.apply(original)
        del current['heroic_str']
        with self.assertRaises(ValueError): policy.correction(original,current)

    def test_nonpositive_and_native_int32_boundaries_preserved(self):
        with patch.object(policy, 'classify', return_value='augment'):
            for value in (-2147483648,-111,0,2147483646,2147483647):
                row = self.item(**dict.fromkeys(policy.FIELDS,value))
                self.assertEqual(policy.apply(row),row)


if __name__ == '__main__': unittest.main()
