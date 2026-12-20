"""Check the guide against quest data without requiring the private wiki release."""

from html import unescape
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import archaeologist_wiki as wiki


class ArchaeologistGuide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan, cls.items, cls.world = (wiki.read(wiki.ROOT/p) for p in wiki.SOURCES)
        zones = {n['zone'] for n in cls.world['npcs']}
        zones.update(src['zone'] for sources in cls.world['drops'].values() for src in sources)
        travel = ''.join(f'<h3 id="loc-{z}">{z}</h3>' for z in sorted(zones))
        pages, cls.starts = wiki.guides(cls.plan, cls.items, cls.world, travel)
        cls.guide = unescape(pages[0]['body'])
        cls.rewards = {p['slug']: unescape(p['body']) for p in pages[1:]}

    def test_each_quest_and_item_pair(self):
        self.assertEqual(len(self.rewards), 10)
        self.assertEqual(sum(map(len, self.starts.values())), 10)
        for quest in self.plan['quests']:
            marker = f'q-{quest["id"]}'
            section = self.guide.split(f'<h2 id="{marker}">')[1].split('<h2')[0]
            self.assertIn(quest['name'], section)
            reward = quest['steps'][-1]['give']
            slug = f'item-{self.items[reward]["id"]}'
            self.assertIn(f'<a href="{slug}.html">{reward}</a>', self.guide)
            self.assertIn(f'href="kunark-archaeologist.html#{marker}"', self.rewards[slug])
            self.assertIn('once', self.rewards[slug])
            for step in quest['steps']:
                for item in step['take'] + [step['give']]:
                    self.assertIn(wiki.content.ALIASES.get(item, item), section)

    def test_quest_details(self):
        self.assertIn('assistance', self.guide)
        self.assertEqual(self.guide.count('Combine in Torn Journal'), 2)
        self.assertIn('2 × Goblin Canine', self.guide)
        self.assertIn('Experiment', self.guide)
        for recipe in self.plan['recipes']:
            self.assertIn('Combine in '+recipe['container'], self.guide)
            for item in recipe['take']:
                self.assertIn(wiki.content.ALIASES.get(item, item), self.guide)
        for npc in self.world['npcs']:
            if npc['role'] == 'quest':
                self.assertIn(', '.join(f'{npc[k]:.1f}' for k in 'yxz'), self.guide)
        for sources in self.world['drops'].values():
            for src in sources:
                self.assertIn(wiki.display(src['name']), self.guide)

    def test_item_names_and_coordinates_match_game(self):
        for label in self.items:
            self.assertIn(wiki.content.ALIASES.get(label, label), self.guide)
        self.assertIn("Auraline's Echo", self.guide)
        self.assertIn('Legion of Cabilis -1', self.guide)
        self.assertIn('Venril Sathir +10', self.guide)
        self.assertIn('Fierfly Candle', self.guide)
        self.assertIn('The Dark Invocation', self.guide)
        self.assertIn('Use the Ancient Blade from Iryal', self.guide)
        self.assertIn('Y, X, Z', self.guide)
        self.assertIn('public zone', self.guide)
        self.assertIn('Remove augments', self.guide)
        self.assertNotIn('Combine in Enchanted Box</th><td>Firefly Candle', self.guide)

    def test_reward_masks_and_effects(self):
        self.assertIn('Warrior, Ranger, Bard, Rogue', self.rewards['item-6287'])
        self.assertNotIn('Combat effect', self.rewards['item-6287'])
        self.assertIn('Improved Damage III', self.rewards['item-910717'])
        self.assertIn('All playable races', self.rewards['item-910767'])
        self.assertIn('Monk', self.rewards['item-910767'])
        self.assertIn("Nature's Wrath at level 46", self.rewards['item-910767'])
        self.assertNotIn('item-36821', self.rewards)

    def test_character_title_and_public_boundary(self):
        self.assertIn('Complete any one', self.guide)
        self.assertIn('first completion of each quest', self.guide)
        self.assertEqual(len(re.findall(r'<h2 id="q-\d+">', self.guide)), 10)
        for body in (self.guide, *self.rewards.values()):
            self.assertNotRegex(body, r'(?i)candidate|\.json|server-mods|/opt/nightcap|QA\b|docs/|\bpreview\b')


if __name__ == '__main__':
    unittest.main()
