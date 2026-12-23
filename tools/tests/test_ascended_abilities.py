import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
import ascended_abilities as a
import ascended_balance


class AscendedAbilities(unittest.TestCase):
    def test_native_spell_item_parity(self):
        header = (ROOT/'server-mods/code/common/ascended_abilities.h').read_text()
        native = re.findall(r'\{(\d+),\s*\w+,\s*([\d, \-]+)\}', header)
        spells = a.spell_rows()
        self.assertEqual(len(native), 7)
        self.assertEqual([r['id'] for r in spells], list(range(44400,44407)))
        self.assertEqual([r['effectid11'] for r in spells], [254]*5+[3,50])
        self.assertEqual([r['effect_base_value11'] for r in spells], [0]*5+[60,25])
        mask = spells[4]
        self.assertEqual([(mask[f'effectid{i}'],mask[f'effect_base_value{i}']) for i in (1,2,3)],
                         [(20,1),(36,-4),(35,-4)])
        for (item, fields), (before, after), spell, hits in zip(native, a.item_rows(), spells, (1,1,3,0,0,0,1), strict=True):
            self.assertEqual(len(spell),237)
            self.assertEqual((spell['targettype'],spell['goodEffect'],spell['cast_time'],spell['mana']), (6,1,0,0))
            self.assertTrue(all(spell[f'classes{i}']==255 for i in range(1,17)))
            self.assertEqual((after['id'],after['clickeffect'],after['clickname']),(int(item),spell['id'],spell['name']))
            self.assertEqual([int(x) for x in fields.split(',')], [
                after['slots'].bit_length()-1,after['clicklevel2'],after['classes'],after['recastdelay'],
                after['recasttype'],spell['buffduration']*6,hits])
            self.assertEqual((after['clicktype'],after['maxcharges'],after['casttime'],after['casttime_']),(4,-1,0,0))
            for k in ('slots','races','classes','reqlevel','reclevel','clicklevel'):
                self.assertEqual(before[k],after[k])
        catalog = json.loads((ROOT/'docs/dungeons/catalog.json').read_bytes())['items']
        cache = {r['id']:r['values'] for r in catalog}
        self.assertEqual((cache[960398]['clickeffect'],cache[960398]['recasttype']), (80,91))
        self.assertTrue(all(cache[960399][key]==value for key,value in after.items()))

    def test_paired_overlay(self):
        for name in ('spells_us.txt','dbstr_us.txt'):
            def append(data):
                return a.content.overlay(data,name,rows=a.spell_rows(),spells_by_id=a.SPELLS)
            raw = append(b'')
            self.assertEqual(len(raw.splitlines()),7)
            self.assertEqual(append(raw),raw)
            with self.assertRaises(ValueError):
                append(raw+raw)
            with self.assertRaises(ValueError):
                append(raw.replace(b'Blood Covenant',b'Unknown').replace(b'18 seconds',b'10 seconds'))

    def test_purchased_plans_and_ability_windows(self):
        self.assertEqual(ascended_balance.run(), (ascended_balance.DATA/'balance.csv').read_text())
