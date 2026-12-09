"""Check current rewards against the exact pre-appearance catalog and native guard."""
import json
from pathlib import Path
import re
import sys
import unittest
from functools import lru_cache

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'docs/dungeons/appearance-20261208')]
from appearance import plan, FIELDS, statement
from dungeon_catalog import appearance_rewards, items, original_rewards
from dungeon_contract import predicate


@lru_cache(None)
def changes():
    return {row['id']:row for row in plan()}


def original_clause(clause, ident, native=False):
    from test_dungeon_sockets import before_sockets
    clause=before_sockets(clause,ident,native)
    row=changes().get(ident)
    if not row:
        return clause
    def term(k,v):
        if not native:
            return predicate({k:v})[1:-1]
        if k=='idfile':
            return 'std::strcmp(i.IDFile,'+json.dumps(v)+')==0'
        return 'i.'+k.title()+'=='+str(v)
    for k,a,b in zip(FIELDS,row['before'],row['after']):
        after=term(k,b)
        assert clause.count(after)==1,(ident,k)
        clause=clause.replace(after,term(k,a))
    return clause


def original_check(sql):
    def undo(clause):
        match=re.search(r'`id` <=> (\d+)(?= AND |\))',clause)
        return original_clause(clause,int(match[1])) if match else clause
    return ' OR '.join(undo(c) for c in sql.split(' OR '))


class Appearance(unittest.TestCase):
    def test_only_appearance_and_same_earned_ids(self):
        current=appearance_rewards()
        self.assertEqual(len(changes()),228)
        for old,new in zip(original_rewards(),current,strict=True):
            a,b=old['values'],new['values']
            self.assertEqual(old,dict(new,values=dict(b,**{k:a[k] for k in FIELDS})))
            self.assertEqual(a!=b,a['id'] in changes())
        self.assertEqual({i for i in changes() if i>=960426},{961011,961031})

    def test_visible_slots_and_named_exceptions(self):
        rows={r['id']:r['values'] for r in items()}
        visible=[v for v in rows.values() if v['slots'] in (4,128,1536,4096,131072,262144,524288)]
        self.assertEqual(len(visible),100)
        self.assertEqual(sum(v['material']==3 for v in visible),94)
        for row in visible:
            material=14 if 'Deepcurrent Robe' in row['Name'] else 1 if any(
                n in row['Name'] for n in ('Reedwoven','Midnight Gloves')) else 3
            self.assertEqual(row['material'],material)
        for ident,icon in ((960217,2114),(960232,2129),(960229,2126),(960082,2122),
                           (960376,940),(960358,633),(960308,1607),(960296,658)):
            self.assertEqual(rows[ident]['icon'],icon)
        for band in range(4):
            for slot in range(7):
                start=960000+band*72+slot*3
                self.assertEqual(len({rows[start+quality]['icon'] for quality in range(3)}),3)

    def test_held_models_and_no_inventory_sql(self):
        self.assertEqual(changes()[960262]['after'],[1287,0,'IT10516'])
        self.assertEqual(changes()[960372]['after'],[1401,0,'IT10683'])
        for reverse in (False,True):
            sql=statement(plan(),reverse)
            self.assertNotIn('inventory',sql.lower())
            self.assertIn('ROW_COUNT()<>228',sql)
            self.assertIn('ROLLBACK; RESIGNAL',sql)
            self.assertEqual(sql.count('UPDATE items '),1)
