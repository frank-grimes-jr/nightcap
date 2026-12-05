"""Authored runtime contracts use exact rounded values without tolerance."""
import copy,json,re,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools'))
from item_stat_contracts import rounded_contract_item
from item_stat_rounding import FIELDS
from dungeon_refresh_contract import rounded_item_contracts
from dungeon_contract import predicate

class Contracts(unittest.TestCase):
    def test_sparse_projection_boundaries_and_protected_fields(self):
        old=dict(id=1,itemclass=0,slots=4,ac=1,hp=-3,mana=0,astr=127,adex=126,aint=128,
                 heroic_mr=3,heroic_fr=8,healamt=13,damage=7,delay=23,focuseffect=148)
        new=rounded_contract_item(old)
        self.assertEqual(new.keys(),old.keys())
        self.assertEqual({k:new[k] for k in ('ac','heroic_mr','heroic_fr','healamt')},dict(ac=5,heroic_mr=5,heroic_fr=10,healamt=15))
        for k in set(old)-{'ac','heroic_mr','heroic_fr','healamt'}:self.assertEqual(old[k],new[k])
        self.assertEqual(rounded_contract_item(new),new)
        self.assertEqual(rounded_contract_item(old|dict(slots=0)),old|dict(slots=0))
    def test_contract_preimage_rejects_and_duplicate_authored_guards_update(self):
        old=dict(id=1,slots=4,hp=13);definitions=[dict(values=old)]
        contract=dict(content=[dict(label=p,sql='SELECT COUNT(*) FROM items WHERE '+predicate(old),expected='1') for p in ('items/0','vigil/items/0')])
        rounded_item_contracts(contract,definitions)
        self.assertTrue(all('`hp` <=> 15' in c['sql'] for c in contract['content']))
        with self.assertRaisesRegex(AssertionError,'preimage drift'):
            rounded_item_contracts(contract,[dict(values=old)])
    def test_exact_generated_diff_boundary(self):
        native=ROOT/'docs/items/stat-rounding-20261205/balance/native'
        old=json.loads((native/'before-runtime-contract.json').read_text());new=json.loads((ROOT/'docs/dungeons/runtime-contract.json').read_text())
        self.assertEqual(old['schema'],new['schema'])
        left={c['label']:c for c in old['content']};right={c['label']:c for c in new['content']}
        self.assertEqual(left.keys(),right.keys())
        changed=[k for k in left if left[k]!=right[k]];self.assertEqual(len(changed),58)
        for label in changed:
            self.assertTrue(label.startswith(('items/','vigil/items/','compact/items/')))
            self.assertEqual(left[label]['expected'],right[label]['expected'])
            def erase(sql):
                for f in FIELDS:sql=re.sub(r'`'+f+r'` <=> -?\d+',f+'=STAT',sql)
                return sql
            self.assertEqual(erase(left[label]['sql']),erase(right[label]['sql']))
if __name__=='__main__':unittest.main()
