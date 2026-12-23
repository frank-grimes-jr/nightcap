"""Check published click timing comparisons against the approved item set."""
import csv
import html
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import ascended_abilities


def article(slug):
    return json.loads((ROOT / 'wiki/articles' / (slug + '.json')).read_bytes())['body']


def timing(value):
    return f'{int(value)/1000:g} s' if int(value) else 'Instant'


def rows(table):
    for row in re.findall(r'<tr>(.*?)</tr>', table, re.S):
        cells = re.findall(r'<td>(.*?)</td>', row, re.S)
        if cells:
            yield tuple(html.unescape(s) for s in cells)


def item_name(name):
    return name.removesuffix(' (Ascended)').removeprefix('Ascended ')


class AscendedClickGuide(unittest.TestCase):
    def test_table_matches_approved_items_only(self):
        with (ROOT / 'config/ascended-clicks.csv').open(encoding='utf8') as f:
            items = list(csv.DictReader(f))
        self.assertEqual(len(items), 72)
        section = article('item-upgrades').split('id="ascended-clicks"')[1].split('<h2')[0]
        abilities, faster = re.findall(r'<table>(.*?)</table>', section, re.S)
        instant = {int(r['id']) for r in items if int(r['new_ms']) == 0}
        self.assertEqual(len(instant), 7)
        self.assertEqual(instant, {item[0] for item in ascended_abilities.ITEMS.values()})
        self.assertCountEqual(rows(abilities), [
            (item_name(item['Name']), item['clickname'],
             ascended_abilities.SPELLS[item['clickeffect']][1], f"{item['recastdelay']} s")
            for _, item in ascended_abilities.item_rows()
        ])
        self.assertCountEqual(rows(faster), [
            (item_name(r['name']), r['effect'], timing(r['old_ms']), timing(r['new_ms']))
            for r in items if int(r['id']) not in instant
        ])

    def test_links_and_planar_exception(self):
        for slug in ('index', 'features', 'changes', 'recent-changes', 'equipment'):
            self.assertIn('item-upgrades.html#ascended-clicks', article(slug))
        guide = article('dungeon-modes')
        self.assertIn('Ascended Visage casts Indomitable Will instantly', guide)
        self.assertIn('Only the Polished Visage casts See Invisible', guide)
        self.assertIn('Ascended Astrolabe takes 3 seconds', guide)
        self.assertIn('Both versions of Maestro’s Unfinished Requiem take 10 seconds', guide)
