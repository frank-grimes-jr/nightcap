"""Authored runtime contracts use exact rounded values without tolerance."""
import copy,json,re,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools'))
from item_stat_contracts import rounded_contract_item
from item_bonus_rounding import FIELDS
from dungeon_refresh_contract import rounded_item_contracts
from dungeon_contract import predicate
from test_dungeon_appearance import original_clause, original_check

class Contracts(unittest.TestCase):
    def test_sparse_projection_boundaries_and_protected_fields(self):
        old=dict(id=1,Name='Example augment',itemclass=0,slots=0,augtype=1,ac=1,hp=-3,mana=0,astr=127,adex=126,aint=128,
                 heroic_mr=3,heroic_fr=8,healamt=13,damage=7,delay=23,focuseffect=148)
        new=rounded_contract_item(old)
        self.assertEqual(new.keys(),old.keys())
        self.assertEqual({k:new[k] for k in ('ac','heroic_mr','heroic_fr','healamt')},dict(ac=1,heroic_mr=3,heroic_fr=8,healamt=15))
        for k in set(old)-{'healamt'}:self.assertEqual(old[k],new[k])
        self.assertEqual(rounded_contract_item(new),new)
        self.assertEqual(rounded_contract_item(old|dict(augtype=0)),old|dict(augtype=0))
    def test_normal_and_unproven_stock_tiers_stay_original(self):
        normal=dict(id=1,Name='Example',itemclass=0,slots=4,augtype=0,hp=13,mana=12,healamt=8,spelldmg=7,
                    ac=3,astr=7,heroic_str=2)
        self.assertEqual(rounded_contract_item(normal),normal)
        tier=normal|dict(id=200001,Name='Example (Polished)')
        self.assertEqual(rounded_contract_item(tier),tier)
        changed=rounded_contract_item(tier,{1:normal})
        self.assertEqual({k:changed[k] for k in FIELDS},dict(hp=15,mana=15,healamt=10,spelldmg=10))
        self.assertTrue(all(changed[k]==tier[k] for k in tier if k not in FIELDS))
    def test_contract_preimage_rejects_and_duplicate_authored_guards_update(self):
        old=dict(id=1,Name='Example augment',itemclass=0,slots=0,augtype=1,hp=13);definitions=[dict(values=old)]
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
        for label, entry in right.items():
            if label.startswith(('items/','vigil/items/','compact/items/')):
                entry['sql']=original_check(entry['sql'])
        changed=[k for k in left if left[k]!=right[k]];self.assertEqual(len(changed),58)
        for label in changed:
            self.assertTrue(label.startswith(('items/','vigil/items/','compact/items/')))
            self.assertEqual(left[label]['expected'],right[label]['expected'])
            def erase(sql):
                for f in FIELDS:sql=re.sub(r'`'+f+r'` <=> -?\d+',f+'=STAT',sql)
                return sql
            self.assertEqual(erase(left[label]['sql']),erase(right[label]['sql']))
    def test_all_native_cases_restore_nonbonus_values_and_normal_rewards(self):
        from dungeon_catalog import items
        from chapterhouse_content import compile_rows
        from warhelm_content import compile_rows as warhelm
        from last_lantern_content import compile_items,native_catalog
        from item_bonus_scope import classify
        groups=(('dungeon_contract.h',[r['values'] for r in items()]+compile_rows()['items']+warhelm()['items'],441),
                ('last_lantern_catalog.h',compile_items(),128))
        native=ROOT/'docs/items/stat-rounding-20261205/balance/native'
        for name,rows,count in groups:
            before=(native/('before-'+name)).read_text(encoding='utf8')
            after=(ROOT/'server-mods/code/common'/name).read_text(encoding='utf8')
            def cases(text):return {int(i):line for i,line in re.findall(r'case (\d+):([^\n]*)',text)}
            left,right=cases(before),cases(after)
            self.assertEqual(len(right),count);self.assertEqual(left.keys(),right.keys())
            def protected(line):return re.sub(r'\.(HP|Mana|HealAmt|SpellDmg)==-?\d+',lambda m:'.'+m[1]+'=BONUS',line)
            for row in rows:
                ident=row['id']
                right[ident]=original_clause(right[ident],ident,native=True)
                self.assertEqual(protected(left[ident]),protected(right[ident]),(name,ident))
                if classify(row)=='outside':self.assertEqual(left[ident],right[ident],('Normal must remain original',ident))
        self.assertEqual((ROOT/'server-mods/code/common/last_lantern_catalog.h').read_text(encoding='utf8'),native_catalog())
if __name__=='__main__':unittest.main()
