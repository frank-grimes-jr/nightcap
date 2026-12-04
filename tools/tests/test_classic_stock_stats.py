import copy
import gzip
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import classic_stock_stats as authored
import thj_stock_scaling as model
import item_scaling_overrides as compiler


class AuthoredStock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog=authored.load()
        cls.candidate=json.loads((ROOT/'docs/balance/classic-20261204/item-policy.json').read_bytes())

    def family(self,ident,approved=False):
        base=model.stock()[ident];result={}
        for tier,label in enumerate(('',' (Polished)',' (Exalted)',' (Ascended)')):
            values=model.reviewed_target(base,tier) if approved else {f:int(base[f]) for f in model.FIELDS} if tier==0 else model.tier_target(base,tier)
            result[ident+200000*tier]=dict(base,**values,id=ident+200000*tier,Name=base['Name']+label,focuseffect=43200,augslot1type=7)
        return result

    def test_every_approved_row_exact_and_noop(self):
        current={}
        for key,row in self.catalog['families'].items():current.update(self.family(int(key),True))
        for key,expected in self.candidate['after'].items():
            for field in model.FIELDS:self.assertEqual(current[int(key)][field],int(expected[field]),(key,field))
        self.assertEqual(model.plan(current)[0],[])

    def test_legacy_and_mixed_converge_without_feedback(self):
        current={};expected={}
        for key in self.catalog['families']:
            ident=int(key);current.update(self.family(ident));expected.update(self.family(ident,True))
        pairs,_=model.plan(current)
        self.assertEqual({r['id'] for _,r in pairs},{int(k) for k in self.candidate['policy']})
        for before,after in pairs:
            self.assertEqual(after,expected[after['id']])
            self.assertEqual(after['focuseffect'],43200)
            self.assertEqual(after['augslot1type'],7)
        for ident in current:
            if (ident//200000)%2:current[ident]=expected[ident]
        pairs,_=model.plan(current)
        for _,after in pairs:current[after['id']]=after
        self.assertEqual(current,expected)
        self.assertEqual(model.plan(current)[0],[])

    def test_custom_normal_tier_and_name_rejected(self):
        ident=int(next(iter(self.catalog['families'])))
        for tier in range(4):
            for approved in (False,True):
                rows=self.family(ident,approved)
                rows[ident+200000*tier]['damage']+=1
                self.assertFalse(model.plan(rows)[0])
            rows=self.family(ident);rows[ident+200000*tier]['Name']+=' custom'
            self.assertFalse(model.plan(rows)[0])

    def test_loader_bounds_allowlist_and_baseline(self):
        key=next(iter(self.catalog['families']));base=model.stock()[int(key)]
        legacy={f:int(base[f]) for f in model.FIELDS}
        for field,value in [('damage',5),('hp',-5),('hp',2147483650),('hp',True),('hp',3)]:
            data=copy.deepcopy(self.catalog);data['families'][key]['targets']['0'][field]=value
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)/'bad.json';p.write_text(json.dumps(data))
                with self.assertRaises(ValueError):authored.load(p)
        with self.assertRaises(ValueError):authored.apply(self.catalog,int(key),'wrong name',0,legacy)
        legacy['ac']+=1
        with self.assertRaises(ValueError):authored.apply(self.catalog,int(key),base['Name'],0,legacy)
        self.assertTrue(set(map(int,self.catalog['families'])).isdisjoint(model.EPICS|model.starter_retune.APPROVED_IDS))
        for ident in (199999,next(iter(model.EPICS)),next(iter(model.starter_retune.APPROVED_IDS))):
            bad=copy.deepcopy(self.catalog);bad['families'][str(ident)]=copy.deepcopy(bad['families'][key])
            model.reviewed_catalog.cache_clear()
            with patch.object(authored,'load',return_value=bad):
                with self.assertRaises(ValueError):model.reviewed_catalog()
        model.reviewed_catalog.cache_clear()

    def test_unlisted_and_future_families_unchanged(self):
        base=dict(next(iter(model.stock().values())),id=199999)
        for tier in range(4):
            legacy={f:int(base[f]) for f in model.FIELDS} if tier==0 else model.tier_target(base,tier)
            self.assertEqual(model.reviewed_target(base,tier),legacy)

    def test_bootstrap_final_order_and_guards(self):
        sql=compiler.block();classic=sql.index('-- BEGIN GENERATED CLASSIC STOCK STATS')
        self.assertGreater(classic,sql.index('CALL nightcap_reviewed_item_scaling();'))
        block=sql[classic:]
        self.assertEqual(block.count(' THEN SIGNAL '),len(self.catalog['families'])*4)
        self.assertEqual(block.count(' UPDATE items SET '),len(self.candidate['policy']))
        self.assertLess(block.rindex(' THEN SIGNAL '),block.index(' UPDATE items SET '))
        self.assertNotIn('SET `damage`',block)
        self.assertNotIn('DELETE FROM',block)
        compiler.sync(check=True)


if __name__=='__main__':unittest.main()
