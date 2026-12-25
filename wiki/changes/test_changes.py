"""Run with the previously published and freshly generated wiki directories."""
from pathlib import Path
import json
import re
import sys
import unittest

from article import anchor, article, read_topics

if __name__ == '__main__':
    previous, current = (Path(name).resolve() for name in sys.argv[1:3])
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
            link = '<a href="changes.html"' + (' aria-current="page"' if path.name == 'changes.html' else '') + '>Compare rules</a>'
            self.assertIn(link, page, path.name)
            self.assertGreaterEqual(page.count('href="changes.html"'), 2, path.name)
            self.assertIn('href="systems.html"', page, path.name)
            self.assertIn('href="search.html"', page, path.name)
            self.assertIn('href="recent-changes.html"', page, path.name)
        for old in (previous / 'dist').glob('*.html'):
            new = current / 'dist' / old.name
            lost = set(Page(old.read_text(encoding='utf-8')).ids) - set(Page(new.read_text(encoding='utf-8')).ids)
            self.assertFalse(lost, (old.name, lost))

    def test_categories_and_rules(self):
        self.assertTrue({'Armor', 'Weapons', 'Quests', 'Inventory'} <= self.topics.keys())
        self.assertGreaterEqual(len(self.topics), 21)
        self.assertGreaterEqual(sum(map(len, self.topics.values())), 211)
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
                     'loot_model.py', 'assets/loot-finder.js', 'assets/loot-finder-model.js']:
            self.assertEqual((previous / name).read_bytes(), (current / name).read_bytes(), name)
        import runpy
        for ref in ['default', 'Nightcap']:
            old = runpy.run_path(str(previous / 'loot_capture.py'))['statements'](ref)
            new = runpy.run_path(str(current / 'loot_capture.py'))['statements'](ref)
            self.assertEqual(old, new)
        for path in (previous / 'dist').glob('*.html'):
            if re.fullmatch(r'item-\d+|zone-[a-z0-9]+|loot-finder|items|zones|build-lab', path.stem):
                def content(p):
                    return p.read_bytes().split(b'<article>')[1].split(b'</article>')[0]
                expected = content(path)
                if path.stem == 'zone-hunt':
                    expected = expected.replace(b'with60/30/8/2quality weights',
                                                b'with 60%, 30%, 8% and 2% chances by quality')
                # Preserve the entire workbench, fixture data and previous copy.
                # Only these two source-reviewed formula notes were added.
                if path.stem == 'build-lab' and b'With 100 Heal Amount' not in expected:
                    expected = expected.replace("Ordinary DoTs receive half effective Spell Damage per tick.".encode(),
                        "Ordinary DoTs receive half effective Spell Damage per tick. Heat Blood and Ignite Blood cast instantly. Damage starts on the next tick.</p><p>Light Healing adds at least 125% of your Heal Amount, rounded down. With 100 Heal Amount, it heals 190 HP before other bonuses.".encode())
                actual = content(current / 'dist' / path.name)
                # Once both releases include Type 7 pages, compare the complete
                # articles, including gem and trophy sections, without stripping.
                if (previous / 'dist/type-7-augments.html').is_file():
                    self.assertEqual(expected, actual, path.name)
                    continue
                if 'type-7-augments' in self.index:
                    if path.stem in {f'item-{n}' for n in range(963200, 963216)}:
                        self.assertIn(f'item-{int(path.stem[5:]) + 96}.html'.encode(), actual)
                        self.assertIn(b'item-upgrades.html#trophies', actual)
                        continue
                    if path.stem in ('items', 'loot-finder'):
                        self.assertIn(b'type-7-augments.html', actual)
                        self.assertIn(b'Original Heartscale' if path.stem == 'loot-finder'
                                      else b'item-upgrades.html#trophies', actual)
                        continue
                    if path.stem.startswith('zone-') and b'id="type-7-gems"' in actual:
                        self.assertIn(b'type-7-augments.html', actual)
                        actual = actual.split(b'<h2 id="type-7-gems">')[0]
                        if path.stem[5:] in ('airplane', 'fearplane', 'hateplane', 'hole', 'kedge',
                                             'permafrost', 'soldungb'):
                            self.assertIn(b'item-upgrades.html#trophies', actual)
                            self.assertIn(expected[:120], actual)
                            continue
                self.assertEqual(expected, actual, path.name)

    def test_paired_drop_catalog(self):
        if 'type-7-augments' not in self.index:
            self.skipTest('Earlier historical comparison')
        sys.path.insert(0, str(current.parent / 'tools'))
        import type7_drops as drops
        for row in drops.items(drops.catalog()):
            slug = f'item-{row["id"]}'
            self.assertEqual(self.index[slug]['title'], row["Name"])
            self.assertIn(drops.stats(row), self.index[slug]['text'])
            if 'Dragonstone' in row["Name"]:
                for term in ('0.5%', '1.5%', 'Level 60', 'ancient racnar'):
                    self.assertIn(term, self.index[slug]['text'])
        for old in (*range(963200, 963216), *range(963220, 963229)):
            for tier in range(4):
                self.assertIn(f'item-{old + tier * 32}', self.index)
        for slug in ('changes', 'type-7-augments', 'kunark-raids', 'features', 'tradeskills'):
            self.assertIn('Prismatic Dragonstone', self.index[slug]['text'])
        for slug in ('item-910767', 'kunark-archaeologist', 'item-6287'):
            self.assertIn(slug, self.index)

    def test_contents_is_a_closed_disclosure_in_normal_flow(self):
        css = (current / 'dist/assets/wiki.css').read_text(encoding='utf8')
        self.assertNotRegex(css, r'\.contents[^{}]*\{[^{}]*position\s*:\s*(sticky|fixed|absolute)')
        self.assertRegex(css, r'details\.contents\s*\{\s*position:\s*static')
        self.assertNotIn('.reading-layout:has(.contents)', css)
        tested = set()
        for path in (previous / 'dist').glob('*.html'):
            previous_html = path.read_text(encoding='utf8')
            # Earlier releases used a bare nav. Current releases use a closed details element.
            before = previous_html.partition('<nav class="contents"')[2]
            if not before:
                before = previous_html.partition('<details class="contents">')[2]
            before = before.partition('</nav>')[0]
            after = (current / 'dist' / path.name).read_text(encoding='utf8')
            self.assertNotIn('<nav class="contents"', after, path.name)
            if before:
                tested.add(path.name)
                self.assertIn('<div class="reading-layout"><details class="contents"><summary>On this page</summary>', after, path.name)
                self.assertIn('</ol></nav></details><article>', after, path.name)
                links = lambda html: re.findall(r'href="#([^"]+)"', html)
                current_links = links(after.split('class="contents">')[1].split('</nav>')[0])
                old_links = links(before)
                if path.name == 'cultural-armor.html':
                    # The walkthrough now precedes the set tables. Keep every
                    # previous destination, including direct links into both.
                    self.assertCountEqual(old_links, [x for x in current_links if x in old_links])
                    self.assertLess(current_links.index('cultural-armor'), current_links.index('cultural-sets'))
                    self.assertEqual(current_links[:2], ['cultural-armor','recipe-book'])
                else:
                    self.assertEqual(old_links, [x for x in current_links if x in old_links], path.name)
                for fragment in current_links:
                    self.assertIn(f'id="{fragment}"', after.split('<article>')[1], path.name)
        self.assertIn('tradeskills.html', tested)

    def test_review_links_and_ability_rules(self):
        from review_history import GROUPS
        rows = [r for group in self.topics.values() for r in group]
        labels = {r[0] for r in rows}
        for group, _, expected in GROUPS:
            self.assertTrue(expected or group == 'Operations')
            self.assertFalse(set(expected) - labels, group)
        for label, link, *_ in rows:
            slug, _, fragment = link.partition('#')
            page = (current / 'dist' / (slug + '.html')).read_text(encoding='utf8')
            if fragment:
                self.assertIn(f'id="{fragment}"', page, label)
        for term in ['Return Bash', 'Consume Item', 'Dimensional Armory', 'Situational Awareness',
                     'Troubadour’s Weapon Mastery', 'Death Touch', '4, 4.4 and 4.8', '54, 56, 58, 62, 64 and 66']:
            self.assertIn(term, self.index['changes']['text'])
        self.assertIn('#awareness target 1', self.index['commands']['text'])
        self.assertNotIn('existing three ranks of Mastery', self.index['multiclass']['text'])
        self.assertIn('Death Touch', self.index['features']['text'])


if __name__ == '__main__':
    unittest.main(argv=sys.argv[:1])
