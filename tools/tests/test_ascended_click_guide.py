"""Check published click timing comparisons against the approved item set."""
import csv
import html
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]


def article(slug):
    return json.loads((ROOT / 'wiki/articles' / (slug + '.json')).read_bytes())['body']


def timing(value):
    return f'{int(value)/1000:g} s' if int(value) else 'Instant'


class AscendedClickGuide(unittest.TestCase):
    def test_table_matches_approved_items_only(self):
        with (ROOT / 'config/ascended-clicks.csv').open(encoding='utf8') as f:
            items = list(csv.DictReader(f))
        self.assertEqual(len(items), 72)
        table = article('item-upgrades').split('id="ascended-clicks"')[1].split('</table>')[0]
        actual = [html.unescape(s) for s in re.findall(r'<td>(.*?)</td>', table)]
        expected = [
            (r['name'].removesuffix(' (Ascended)').removeprefix('Ascended '),
             r['effect'], timing(r['old_ms']), timing(r['new_ms'])) for r in items
        ]
        self.assertCountEqual(list(zip(*[iter(actual)] * 4, strict=True)), expected)

    def test_links_and_planar_exception(self):
        for slug in ('index', 'features', 'changes', 'recent-changes', 'equipment'):
            self.assertIn('item-upgrades.html#ascended-clicks', article(slug))
        guide = article('dungeon-modes')
        self.assertIn('Ascended Visage casts instantly', guide)
        self.assertIn('Ascended Astrolabe takes 3 seconds', guide)
        self.assertIn('Both versions of Maestro’s Unfinished Requiem take 10 seconds', guide)
