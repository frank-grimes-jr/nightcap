"""Player instructions must agree with the item, shortcuts and title grants."""
import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def article(slug):
    return json.loads((ROOT / 'wiki/articles' / (slug + '.json')).read_bytes())['body']


class ReliquaryGuide(unittest.TestCase):
    def test_manual_storage_and_shortcuts(self):
        guide = article('equipment')
        self.assertEqual(guide.count('id="reliquary"'), 1)
        self.assertIn('Automatic loot, Sort Bags and Sell All skip it', guide)
        self.assertIn('first general inventory slot', guide)
        self.assertIn('Automatic loot always skips', article('advanced-loot'))
        for slug in ('index', 'commands', 'tunnel', 'advanced-loot', 'features', 'titles', 'recent-changes'):
            self.assertIn('href="equipment.html#reliquary"', article(slug), slug)
        for slug in ('commands', 'index', 'equipment', 'recent-changes', 'titles'):
            self.assertIn('<code>/clickies</code>', article(slug), slug)

    def test_title_requirements(self):
        titles = article('titles')
        self.assertNotIn('open a window to earn a title', titles)
        self.assertIn('href="titles.html#relic-titles"', article('equipment'))
        header = (ROOT / 'server-mods/code/common/reliquary_protocol.h').read_text()
        awards = re.search(r'Awards\[\] = \{([0-9, ]+)\}', header).group(1)
        sql = (ROOT / 'eq-solo-gm/scripts/packwell_reliquary.sql').read_text()
        suffixes = re.findall(r"\(9955\d\d,10\d,'([^']+)'\)", sql)
        self.assertEqual(len(suffixes), 8)
        for count, suffix in zip(awards.split(','), suffixes[:6], strict=True):
            self.assertIn(f'>{count.strip()}</th><td>{suffix}</td>', titles)
        for suffix in suffixes[6:]:
            self.assertIn(suffix, titles)
        self.assertIn('The Road to Kunark', article('equipment'))


if __name__ == '__main__':
    unittest.main()
