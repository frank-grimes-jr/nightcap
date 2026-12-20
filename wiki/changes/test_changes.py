"""Run with the previously published and freshly generated wiki directories."""
from pathlib import Path
import json
import re
import sys
import unittest

from article import anchor, article, read_topics

if __name__ == '__main__':
    previous, current = map(Path, sys.argv[1:3])
    sys.path.insert(0, str(current))
    from test_wiki import Page


class ChangesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (current / 'dist/changes.html').read_text(encoding='utf-8')
        cls.index = {item['slug']:item for item in json.loads((current / 'dist/search-index.json').read_bytes())}
        cls.topics = {k:v for group in read_topics().values() for k,v in group.items()}

    def test_every_page_has_navigation_and_preserves_old_bookmarks(self):
        for path in (current / 'dist').glob('*.html'):
            page = path.read_text(encoding='utf-8')
            link = '<a href="changes.html"' + (' aria-current="page"' if path.name == 'changes.html' else '') + '>Changes</a>'
            self.assertGreaterEqual(page.count(link), 2, path.name)
            self.assertIn('href="recent-changes.html"', page, path.name)
        for old in (previous / 'dist').glob('*.html'):
            new = current / 'dist' / old.name
            lost = set(Page(old.read_text(encoding='utf-8')).ids) - set(Page(new.read_text(encoding='utf-8')).ids)
            self.assertFalse(lost, (old.name, lost))

    def test_categories_and_rules(self):
        self.assertTrue({'Armor', 'Weapons', 'Quests', 'Inventory'} <= self.topics.keys())
        self.assertGreaterEqual(len(self.topics), 19)
        for title, rows in self.topics.items():
            self.assertIn(f'href="#{anchor(title)}"', self.html)
            self.assertGreaterEqual(len(rows), 3)
            for label, target, base, nightcap in rows:
                self.assertTrue(label and target and base and nightcap and base != nightcap)
                for text in (base, nightcap):
                    for sentence in re.split(r'(?<=[.!?])\s+', text):
                        self.assertLessEqual(len(sentence.split()), 25, sentence)
        self.assertIn('without confirmation', self.html)
        self.assertIn('7% Ascended', self.html)
        self.assertIn('2% Ascension', self.html)
        self.assertIn('Master Yael', self.html)
        self.assertIn('Collector’s Journal', self.html)
        self.assertIn('permanent oath', self.html)

    def test_search_and_reading_paths(self):
        self.assertIn(article()['body'], self.html)
        self.assertEqual(self.index['changes']['title'], 'Changes')
        self.assertIn('RoF2', self.index['changes']['keywords'])
        self.assertIn('changes.html', (current / 'dist/sitemap.xml').read_text())
        for name in ['index', 'features', 'getting-started', 'recent-changes', 'all-pages']:
            html = (current / ('dist/' + name + '.html')).read_text(encoding='utf-8')
            self.assertIn('href="changes.html"', html.split('<article>')[1], name)
        for title in self.topics:
            self.assertIn(title, self.index['changes']['text'])

    def test_catalog_and_existing_reward_pages(self):
        for name in ['catalog.json', 'last-lantern-catalog.json', 'build-lab-data.json',
                     'loot_capture.py', 'loot_model.py', 'assets/search.js', 'dist/assets/search.js']:
            self.assertEqual((previous / name).read_bytes(), (current / name).read_bytes(), name)
        for path in (previous / 'dist').glob('*.html'):
            if re.fullmatch(r'item-\d+|zone-[a-z0-9]+|loot-finder|items|zones|build-lab', path.stem):
                def content(p):
                    return p.read_bytes().split(b'<article>')[1].split(b'</article>')[0]
                self.assertEqual(content(path), content(current / 'dist' / path.name), path.name)
        for slug in ('item-910767', 'kunark-archaeologist', 'item-6287'):
            self.assertIn(slug, self.index)


if __name__ == '__main__':
    unittest.main(argv=sys.argv[:1])
