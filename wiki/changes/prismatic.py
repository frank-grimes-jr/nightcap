"""Apply the Prismatic guide to a fresh copy of the published 20261220-history-v1 source."""
from pathlib import Path
import json
import sys

from article import article, DATE

GIT = Path(__file__).resolve().parents[1]
HEADING = '<h2 id="prismatic">'
SOURCE = 'docs/ops/prismatic-scales/README.md'
GUIDE = 'tradeskills.html#prismatic'


def write(path, obj):
    path.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode())


def update(wiki):
    directory = wiki / 'articles'
    changes = {}

    def edit(slug, old, new):
        path = directory / (slug + '.json')
        data = json.loads(path.read_bytes())
        if data['body'].count(old) != 1 or new in data['body']:
            raise ValueError(f'Review predecessor for {slug}')
        data['body'] = data['body'].replace(old, new)
        data['updated'] = DATE
        data['sources'].append(SOURCE)
        changes[path] = data
        return data

    # The Git article contains the current section, but earlier, unrelated guide text.
    git = json.loads((GIT / 'articles/tradeskills.json').read_bytes())
    path = directory / 'tradeskills.json'
    previous = json.loads(path.read_bytes())['body']
    if not previous.endswith('wrist, hands, chest, legs or feet.</p>'):
        raise ValueError('Check the end of the Tradeskills guide')
    page = edit('tradeskills', previous[previous.index(HEADING):], git['body'][git['body'].index(HEADING):])
    page['keywords'] = git['keywords']
    page['summary'] = git['summary']

    link = f'<a href="{GUIDE}">Prismatic scales</a>'
    edit('index', 'Craft equipment and use Craft All.', f'Make {link} or use Craft All.')
    edit('features', '<li id="exploration">',
         f'<li>{link} — Craft a level 50 type 7 augment from a white or red dragon scale and a gem.</li><li id="exploration">')
    edit('classic-raid-augments', '</p><table>',
         f'</p><p>Lady Vox and Lord Nagafen also drop materials for {link}. '
         'The trophy chances below apply only to the type 22 augments.</p><table>')
    edit('kunark-raids', 'Ordinary gear and spells can repeat.</p>',
         'Ordinary gear and spells can repeat.</p>'
         f'<p>Use the white scales from Gorenaire or the red scales from Talendor or Zordakalicus Ragefire to craft {link}.</p>')
    edit('equipment', '<h2 id="distiller">',
         f'<h2 id="prismatic-scales">Type 7 dragon augments</h2><p>Craft {link} for healing, magic or dodging. '
         'A chest piece with both socket types can hold a scale and a type 22 raid trophy.</p>\n<h2 id="distiller">')
    edit('tunnel', '<h2 id="shop-pages">',
         f'<p>For {link}, buy a Black Sapphire from Tessa near the bank. '
         'Della sells the Jeweler’s Kit, Star Ruby and Fire Emerald at Jewelcrafting Supplies.</p>\n<h2 id="shop-pages">')
    edit('travel', 'a chance at Red Dragon Scales.', f'a chance at Red Dragon Scales for {link}.')
    edit('recent-changes', '<h2 id="expanded-changes">',
         '<h2 id="prismatic-guide">December 20, 2026 · Dragon scales and gems</h2>\n'
         f'<p>The {link} guide lists Classic and Kunark dragons, drop chances and tunnel merchants. '
         'Check the gem for each recipe before you combine.</p>\n<h2 id="expanded-changes">')
    changes[directory / 'changes.json'] = article()
    for path, data in changes.items():
        write(path, data)


if __name__ == '__main__':
    update(Path(sys.argv[1]))
