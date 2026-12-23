"""Dungeon sockets share the Classic equipment rules and leave all other fields intact."""
from collections import Counter
import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from dungeon_catalog import items
from chapterhouse_content import compile_rows as vigil
from warhelm_content import compile_rows as compact


class DungeonSockets(unittest.TestCase):
    def test_all_slots(self):
        rows=[r['values'] for r in items()]+vigil()['items']+[r for r in compact()['items'] if r['id']!=990510]
        self.assertEqual(len(rows),440)
        counts=Counter()
        for r in rows:
            if r['itemclass'] or r['augtype']:
                expected=()
            elif r['itemtype']!=10:
                expected=(4,20)
            elif r['slots'] in (4,128,4096,131072,262144,524288):
                expected=(7,21,22)
            elif r['slots']==1536:
                expected=(7,21)
            else:
                expected=(7,)
            counts[expected]+=1
            for i in range(1,7):
                actual=tuple(r[f'augslot{i}{k}'] for k in ('type','visible','unk2'))
                self.assertEqual(actual,(expected[i-1],1,0) if i<=len(expected) else (0,0,0),(i,r['Name']))
        self.assertEqual(counts[()],50)
        self.assertEqual(counts[(4,20)],144)
        self.assertEqual(counts[(7,)],146)
        self.assertEqual(counts[(7,21)]+counts[(7,21,22)],100)

    def test_exact_predecessor_and_saved_ids(self):
        from dungeon_catalog import appearance_rewards, socket_rewards
        from dungeon_sockets import FIELDS
        current=items()
        self.assertEqual(json.loads((ROOT/'docs/dungeons/catalog.json').read_bytes())['items'],current)
        for a,b in zip(appearance_rewards(),socket_rewards(),strict=True):
            self.assertEqual(a,dict(b,values=dict(b['values'],**{k:0 for k in FIELDS})))
        gloves=next(r['values'] for r in current if r['id']==960229)
        self.assertEqual([gloves[k] for k in ('icon','material','augslot1type','augslot2type','augslot3type')],[2126,3,7,21,22])


from functools import lru_cache
sys.path.insert(0,str(ROOT/'docs/dungeons/sockets-20261209'))
from socket_policy import plan, statement, FIELDS
from dungeon_contract import predicate


@lru_cache(None)
def changes():
    return {r['id']:r for r in plan()}


def before_sockets(clause, ident, native):
    # Reverse only the two subsequent cast-time changes before checking the older release.
    if ident in (960399, 960413):
        cast = 0 if ident == 960399 else 3000
        for suffix in ('', '_'):
            def timing(n):
                if native:
                    return f'i.CastTime{suffix}=={n}'
                return predicate({'casttime'+suffix:n})[1:-1]
            assert clause.count(timing(cast)) == 1, ident
            clause = clause.replace(timing(cast), timing(10000))
    if ident not in changes():
        return clause
    for field, value in zip(FIELDS, changes()[ident]['after'], strict=True):
        if value==0:
            continue
        def term(n):
            if native:
                prop='Type' if field.endswith('type') else 'Visible'
                return f'i.AugSlot{prop}[{int(field[7])-1}]=={n}'
            return predicate({field:n})[1:-1]
        assert clause.count(term(value))==1,(ident,field)
        clause=clause.replace(term(value),term(0))
    return clause


class SocketMigration(unittest.TestCase):
    def test_sql_edits_only_reviewed_socket_fields(self):
        rows=plan()
        self.assertEqual(len(rows),390)
        for reverse in (True,False):
            code=statement(rows,reverse)
            self.assertEqual(code.count('UPDATE items '),1)
            self.assertNotIn('inventory',code)
            self.assertIn('ROW_COUNT()<>390',code)
            assignments=code.split('UPDATE items ')[1].split(' SET ')[1].split(' WHERE ')[0]
            self.assertEqual([s.split('=')[0] for s in assignments.split(',')],['i.'+f for f in FIELDS])

    def test_conflicting_sockets_are_rejected(self):
        from dungeon_sockets import add_sockets
        gloves=next(r['values'] for r in items() if r['id']==960229)
        with self.assertRaises(ValueError):
            add_sockets(dict(gloves,augslot1type=8))
