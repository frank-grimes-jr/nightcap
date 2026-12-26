"""Beginner introductions, reference anchors and real example contracts."""
import json
import re
import unittest
import build
import cultural_guide
import systems


class GuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {a['slug']:a for a in build.load_articles()}

    def test_velious_final_objective_and_seal(self):
        guide = self.pages['velious']['body']
        self.assertLess(guide.index('Talendor'), guide.index('id="phara-dar"'))
        self.assertLess(guide.index('Defeat Phara Dar'), guide.index('hail the Ancient Chronicler again'))
        self.assertIn('Grind kills do not count', guide)
        self.assertIn('kunark-raids.html#seal', guide)
        self.assertIn('velious.html#phara-dar', self.pages['kunark-raids']['body'])
        self.assertIn('then defeat Phara Dar', self.pages['changes']['body'])

    def test_systems_explain_before_instructing(self):
        self.assertEqual(len(systems.START), len(systems.TOPICS))
        for slug,*_ in systems.TOPICS:
            with self.subTest(slug=slug):
                page = self.pages[slug]
                self.assertIn(slug, systems.START)
                self.assertEqual(page['summary'], systems.START[slug][1])
                self.assertTrue(page['body'].startswith('<dl class="eq-comparison">'))
                self.assertIn('<dt>Nightcap</dt>',page['body'])
                self.assertIn('Nightcap', page['body'].split('<h2')[0])
                self.assertIn(slug+'.html',self.pages['systems']['body'])

    def test_provenance_and_grades(self):
        examples = json.loads(cultural_guide.EXAMPLES.read_bytes())
        approved = {r['recipe_id']:r['ascended_item_id'] for r in
                    json.loads((build.ROOT.parent/'docs/items/cultural-armor-catalog.json').read_bytes())}
        for skill, ids in cultural_guide.TRADES.items():
            group = [r for r in examples if r['skill']==skill]
            self.assertEqual(tuple(r['recipe'] for r in group),ids)
            self.assertEqual(tuple(r['grade'] for r in group), cultural_guide.GRADES)
            for r in group:
                self.assertEqual(approved[r['recipe']],r['item'])
                self.assertGreater(len(r['inputs']),2)
                self.assertFalse(any(k in approved.values() for k,name,n in r['inputs']))
        self.assertEqual([r['trivial'] for r in examples],[195,222,275,107,122,335])
        self.assertEqual(examples[1]['faith'],'Mithaniel Marr')
        self.assertIn([22549,'Imbued Diamond',1],examples[1]['inputs'])
        self.assertEqual(examples[5]['classes'],['Druid'])

    def test_read_without_scripts(self):
        text = self.pages['cultural-armor']['body']
        self.assertLess(text.index('id="cultural-armor"'),text.index('id="cultural-sets"'))
        for anchor in ['cultural-armor','cultural-sets','kunark-smithing','kunark-stats','kunark-cultural','next-guides']:
            self.assertEqual(text.count(f'id="{anchor}"'),1)
        for row in json.loads(cultural_guide.EXAMPLES.read_bytes()):
            block = text.split('id="recipe-'+str(row['recipe'])+'"')[1].split('</section>')[0]
            self.assertNotIn(' hidden', block)
            self.assertIn(row['name']+' (Ascended)',block)
            for key,name,count in row['inputs']:
                self.assertIn(f'{count} ×</b> <a href="search.html?kind=item&amp;id={key}">{name}</a>',block)
        self.assertIn('125 HP, 2 AC and 130 mana',text)
        self.assertIn('Mugs of Sea Foam',text)
        self.assertIn('all three grades from level 1',text)
        self.assertIn('Each recipe makes a new belt',text)
        for page in ['index','features','changes','tradeskills','recent-changes']:
            self.assertIn('cultural-armor.html',self.pages[page]['body'])
        self.assertEqual(len(re.findall('class="waist-recipe"',text)),6)


if __name__ == '__main__':
    unittest.main()
