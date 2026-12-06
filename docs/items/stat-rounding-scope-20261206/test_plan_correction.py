import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import plan_correction as m


class PlanTests(unittest.TestCase):
    def fixture(self):
        saved=dict.fromkeys(m.historical.FIELDS,0)
        saved.update(id=100,Name='Test Armor',itemclass=0,slots=2,augtype=0,
                     hp=111,astr=7,before_hash='b'*64,after_hash='a'*64)
        current=m.historical.apply(saved);current['full_hash']=saved['after_hash']
        return saved,current

    def test_restore_original_normal_and_prove_untouched_rows(self):
        saved,current=self.fixture()
        other=copy.deepcopy(current);other.update(id=101,Name='Untouched',full_hash='c'*64,hp=100,astr=10)
        records,summary=m.plan([saved],{100:current,101:other})
        self.assertEqual(len(records),1)
        self.assertEqual(records[0]['scope'],'outside')
        self.assertEqual(records[0]['after']['hp'],111)
        self.assertEqual(records[0]['after']['astr'],7)
        self.assertEqual(summary['untouched_definitions'],1)
        other['full_hash']='d'*64
        self.assertNotEqual(m.plan([saved],{100:current,101:other})[1]['outside_sha256'],summary['outside_sha256'])

    def test_full_row_drift_refuses_even_when_all_stat_values_match(self):
        saved,current=self.fixture();current['full_hash']='e'*64
        with self.assertRaisesRegex(ValueError,'Full item drift'):m.plan([saved],{100:current})

    def test_missing_and_duplicate_originals_refuse(self):
        saved,current=self.fixture()
        with self.assertRaises(ValueError):m.plan([saved],{})
        with self.assertRaises(ValueError):m.plan([saved,saved],{100:current})

    def test_new_unreviewed_augment_requires_review(self):
        saved,current=self.fixture()
        other=copy.deepcopy(current);other.update(id=101,Name='New Augment',augtype=128,hp=111)
        with self.assertRaisesRegex(ValueError,'outside original migration'):
            m.plan([saved],{100:current,101:other})


if __name__=='__main__':unittest.main()
