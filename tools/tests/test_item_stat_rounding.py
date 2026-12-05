import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import item_stat_rounding as policy


class RoundingTests(unittest.TestCase):
    def item(self, **values):
        return dict(dict.fromkeys(policy.FIELDS, 0), id=960404, itemclass=0,
                    slots=2, augtype=0, damage=13, delay=27, haste=13,
                    focuseffect=123, **values)

    def test_all_signed_primary_values_preserve_bounds_and_nonpositives(self):
        for value in range(-128, 128):
            actual = policy.rounded(value, 'astr')
            self.assertGreaterEqual(actual, value)
            self.assertLessEqual(actual, 127)
            if 0 < value <= 125:
                self.assertEqual(actual % 5, 0)
                self.assertLess(actual - value, 5)
            else:
                self.assertEqual(actual, value)

    def test_existing_custom_gear_and_stock_use_same_policy(self):
        for ident in (4852, 204852, 960404, 940481):
            row = self.item();row.update(id=ident, hp=46, mana=23, healamt=11,
                                       spelldmg=7, heroic_str=1, astr=13, ac=22)
            out = policy.apply(row)
            self.assertEqual([out[k] for k in ('hp','mana','healamt','spelldmg','heroic_str','astr','ac')],
                             [50,25,15,10,5,15,25])
            self.assertEqual(policy.apply(out), out)
            self.assertEqual({k:out[k] for k in row if k not in policy.FIELDS},
                             {k:row[k] for k in row if k not in policy.FIELDS})
            self.assertEqual(row['hp'], 46)

    def test_slotless_augment_is_included(self):
        row=self.item();row.update(slots=0,augtype=128,healamt=2)
        self.assertEqual(policy.apply(row)['healamt'],5)

    def test_non_equipment_and_cosmetic_zero_stats(self):
        for changes in ({'itemclass':1},{'itemclass':2},{'slots':0},{'id':1048576}):
            row=self.item();row.update(hp=13,**changes)
            self.assertEqual(policy.apply(row),row)
        self.assertEqual(policy.apply(self.item()),self.item())

    def test_no_overflow_or_negative_rounding(self):
        for value in (-2147483648,-7,0,2147483646,2147483647):
            self.assertEqual(policy.rounded(value,'hp'),value)
        self.assertEqual(policy.rounded(2147483644,'hp'),2147483645)
        for field,value in [('astr',128),('hp',2147483648)]:
            self.assertEqual(policy.rounded(value,field),value)
        for field,value in [('damage',7),('hp',True)]:
            with self.assertRaises(ValueError):policy.rounded(value,field)

    def test_no_quality_inversion(self):
        values=[policy.rounded(x,'hp') for x in range(10001)]
        self.assertEqual(values,sorted(values))


if __name__=='__main__':unittest.main()
