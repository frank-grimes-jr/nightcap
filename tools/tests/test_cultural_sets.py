import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cultural_sets import COLUMNS, ROOT, stats, grade

class CulturalStats(unittest.TestCase):
    def test_progression(self):
        row=dict.fromkeys(COLUMNS,0)
        row.update(id=602981,deity=0,slots=1<<20,ac=18,awis=5)
        self.assertEqual(grade(row,262),'basic')
        self.assertEqual(grade(dict(row,id=621191),122),'imbued')
        self.assertEqual(grade(dict(row,deity=256),222),'imbued')
        self.assertEqual(grade(row,275),'mastercrafted')
        self.assertEqual(grade(dict(row,deity=256),335),'mastercrafted')
        hp=[stats(row,t,g)[2]['hp'] for t,g in [(262,'basic'),(96,'imbued'),(222,'imbued'),(275,'mastercrafted')]]
        self.assertEqual(hp,[40,45,60,90])

    def test_marr(self):
        old=dict.fromkeys(COLUMNS,0)
        old.update(ac=18,slots=1<<20,awis=4,astr=8,mr=4,heroic_str=2,heroic_wis=1)
        self.assertEqual(stats(old,222)[2],dict(ac=28,hp=60,mana=50,astr=15,awis=15,aint=0,
            heroic_str=5,heroic_wis=5,heroic_int=0,mr=15,healamt=15,spelldmg=10))

    def test_preserve_strong_fields(self):
        row=dict.fromkeys(COLUMNS,0)
        row.update(slots=1<<20,ac=38,hp=160,heroic_str=10,healamt=25,spelldmg=20)
        for trivial in (100,160,222,250,275,335):
            result=stats(row,trivial)[2]
            self.assertGreater(result['ac'],38)
            self.assertTrue(all(result[k]>=row[k] for k in COLUMNS))
            self.assertEqual(result['mana'],0)

    def test_class_roles_and_slots(self):
        row=dict.fromkeys(COLUMNS,0)
        row.update(slots=1536,ac=8,aint=4)
        wrist=stats(row,222)[2]
        self.assertGreater(wrist['spelldmg'],wrist['healamt'])
        self.assertEqual(wrist['heroic_wis'],0)
        row['slots']=131072
        self.assertGreater(stats(row,222)[2]['hp'],wrist['hp'])

    def test_catalog_scope(self):
        import re
        catalog=json.loads((ROOT/'docs/items/cultural-armor-catalog.json').read_bytes())
        ids={row['ascended_item_id'] for row in catalog}
        header=(ROOT/'server-mods/code/zone/cultural_catalog.h').read_text()
        pieces=[int(i) for i in re.findall(r'^\s*\{(\d+),',header,re.M)]
        self.assertEqual(len(ids),944)
        self.assertEqual(len(pieces),615)
        self.assertEqual(pieces,sorted(set(pieces)))
        self.assertTrue(set(pieces)<ids)
        self.assertNotIn(23414,pieces)

    def test_thresholds(self):
        row=dict.fromkeys(COLUMNS,0)
        row.update(slots=1<<20,ac=10)
        for threshold in [150,200,250,275,325]:
            self.assertLess(stats(row,threshold-1)[2]['hp'],stats(row,threshold)[2]['hp'])

if __name__=='__main__':
    unittest.main()
