"""Production-derived, offline Kunark item comparisons and SQL boundary checks."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cultural_tuning import *


class Tuning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load()
        cls.cases=dict((x['id'],(x,g)) for x,g in comparisons(cls.data))
        cls.items={x['id']:x for x in cls.data['items']+cls.data['peers']}
        cls.plan=json.loads((DOC/'plan.json').read_bytes())

    def test_pair_controls(self):
        a,p=self.items[623408],self.items[604543]
        legal=lambda u,v:match(u,v,self.data['creation'])
        self.assertIn(2,legal(a,p))
        for changes in (dict(quality=0),dict(expansion=2),dict(classes=16),dict(armor='Robe'),
                        dict(races=2),dict(slots=128),dict(deity=512),dict(reqlevel=61),
                        dict(npc=108053),dict(npc=0),dict(pool=1),dict(spawn=999999),
                        dict(spawn=None),dict(chance=0),dict(name='Deepwater Helm (Epic)'),
                        dict(id=404543),dict(target='Ordinary'),dict(minstatus=1)):
            self.assertFalse(legal(a,dict(p,**changes)),changes)
        robe=self.items[610845]
        self.assertFalse(legal(self.items[623887],robe))
        self.assertFalse(legal(self.items[624268],robe))
        self.assertTrue(legal(self.items[624294],robe))
        self.assertFalse(legal(self.items[624294],dict(robe,npc=108053)))
        self.assertFalse(legal(dict(self.items[624294],sockets=[7,21]),robe))

    def test_complete(self):
        self.assertEqual({i for i in self.cases},{r['ascended_item_id'] for r in CATALOG})
        self.assertEqual(sum(len(x['recipes']) for x,g in self.cases.values()),1041)
        self.assertEqual(Counter(x['grade'] for x,g in self.cases.values()),
                         Counter(Basic=223,Imbued=236,Mastercrafted=485))
        self.assertEqual(Counter(t for x,g in self.cases.values() for t in {k[0] for k in g}),
                         Counter(Ordinary=122,Elite=108,Raid=139,Peak=3,Trakanon=28))
        self.assertEqual({x['id'] for x,g in self.cases.values() if any(t=='Peak' for t,_ in g)},ROBES)
        for item,(x,g) in self.cases.items():
            for (t,job),pairs in g.items():
                self.assertEqual(len(pairs),len({p['id'] for p,_,_ in pairs}))
                for p,race,faith in pairs:
                    j=self.data['classes'].index(job)
                    r=self.data['races'].index(race)
                    self.assertIn([r,j,faith],self.data['creation'])
                    self.assertEqual(x['armor'],p['armor'])
                    self.assertEqual(x['slots'],p['slots'])
                    self.assertTrue(x['classes']&p['classes']&(1<<j))
                    self.assertTrue(x['races']&p['races']&(1<<r))
                    self.assertTrue(all(v['deity'] in (0,faith) for v in (x,p)))
                    self.assertEqual(p['target'],t)
                    self.assertTrue(p['quality']>0 and p['chance']>0 and p['expansion']==1)

    def test_scope(self):
        counts=Counter()
        seen=set()
        for item,(x,g) in self.cases.items():
            new=tune(x,g)
            self.assertEqual(set(new),set(FIELDS))
            if new=={f:x[f] for f in FIELDS}:
                continue
            delta=self.plan['changes'][str(item)]
            seen.add(str(item))
            self.assertEqual(new,delta['after'])
            self.assertEqual({f:x[f] for f in FIELDS},delta['before'])
            self.assertTrue(any(t==TARGET[x['grade']] for t,_ in g))
            self.assertTrue(all(new[f]>=x[f] for f in ('mr','hp','mana')))
            self.assertEqual(bool(new['mana']),bool(x['mana']))
            if new['ac']<x['ac']:
                self.assertTrue(x['grade']=='Mastercrafted' and new['hp']>=x['hp']+10)
                self.assertGreaterEqual(new['ac'],round(.8*x['ac']))
            counts[x['grade']]+=1
        self.assertEqual(seen,set(self.plan['changes']))
        self.assertEqual(counts,Counter(Basic=57,Imbued=93,Mastercrafted=129))
        self.assertFalse(seen.intersection({'623414','623884'}))

    def test_examples(self):
        def stats(k):
            return tuple(tune(*self.cases[k]).values())[:3]
        self.assertEqual(stats(623408),(39,90,80))
        self.assertEqual(stats(623415),(39,90,80))
        self.assertEqual(stats(623887),(86,155,105))
        for k in ROBES:
            self.assertEqual(stats(k),(35,115,105))
            self.assertEqual(self.items[k]['sockets'],[7,21,22])

    def test_rehearsal(self):
        r=json.loads((DOC/'rehearsal.json').read_bytes())
        self.assertEqual(r['before'],r['restored'])
        self.assertEqual(r['changed'],len(self.plan['changes']))
        for t in r['before']:
            self.assertEqual(r['before'][t]==r['after'][t],t!='items')
        for f in ['forward','rollback']:
            sql=migration(self.plan,f=='rollback')
            self.assertEqual(sql,(DOC/(f+'.sql')).read_text())
            self.assertEqual(digest(sql.encode()),r[f+'_sha256'])
        self.assertTrue(r['exact_diff'] and r['rollback_rejected_on_drift'] and r['replay_rejected'])


if __name__=='__main__':
    unittest.main()
