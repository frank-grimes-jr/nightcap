"""Stage the cultural armor guide from the retained Dragonstone wiki source."""
from pathlib import Path
import json, hashlib, re, shutil, sys

root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(root / 'wiki/changes'))
import article

read = lambda path: json.loads(path.read_bytes())
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
date = '2026-12-21'
link = '<a href="tradeskills.html#cultural-armor">cultural armor</a>'
section = (
    '<h2 id="cultural-armor">Craft Ascended cultural armor</h2>'
    '<p>On success, 1,041 smithing and tailoring recipes give Ascended armor. '
    'These recipes make 944 different pieces. Some pieces have more than one recipe. '
    'You do not need the Reforging Box for these pieces.</p>'
    '<p>The same ingredients, skill checks and chances of failure apply. '
    'Other recipes in the same forge or kit keep their usual results. '
    'Weapons, jewelry, materials and armor you already own keep their quality.</p>'
    '<h3>Imbued Field Plate Girdle for Mithaniel Marr</h3>'
    '<p>Use the Freeport Forge in West Freeport at <code>/loc -355, 42, -10</code> '
    'or the Royal Qeynos Forge in South Qeynos at <code>/loc 374, -369, 0</code>. '
    'The recipe becomes trivial at Smithing 222.</p>'
    '<p>Use two pieces of High Quality Folded Sheet Metal and one of each item below.</p>'
    '<ul><li>Smithy Hammer</li><li>Chain Jointing</li><li>Leather Padding</li>'
    '<li>Plate Belt Mold</li><li>Sea Temper</li><li>Imbued Diamond</li></ul>'
    '<p>The Imbued Diamond selects the Mithaniel Marr version. Other gems make girdles with the same name for different deities. '
    'A success gives one Ascended girdle. You get the hammer back on success or failure.</p>'
    '<p>For Sea Temper, combine Fish Wine, Saltwater Seaweed and two Mugs of Sea Foam in a brew barrel. '
    'At Fishing 50, you can catch Saltwater Seaweed in the Ocean of Tears or Timorous Deep. '
    'Cyclopes in the Ocean of Tears can drop Mugs of Sea Foam.</p>'
)
blocks = {
    'tradeskills': section,
    'equipment': f'<p>Selected {link} recipes give Ascended pieces on success. Armor you already own keeps its quality.</p>',
    'features': f'<p>Smiths and tailors can make 944 pieces of Ascended {link} directly.</p>',
    'index': f'<p>Craft Ascended {link} with Smithing or Tailoring.</p>',
    'recent-changes': '<h2 id="cultural-armor">December 21, 2026 · Ascended cultural armor</h2>'
                      f'<p>On success, 1,041 {link} recipes now give Ascended armor. '
                      'The guide includes the Imbued Field Plate Girdle for Mithaniel Marr.</p>',
}

def write(path, obj):
    path.write_bytes((json.dumps(obj, indent=2, ensure_ascii=False)+'\n').encode())

def update(wiki):
    for slug, content in blocks.items():
        path = wiki / 'articles' / (slug + '.json')
        page = read(path)
        body = page['body'].replace(' The separate finished cultural-armor output proposal is not released.', '')
        if content in body:
            continue
        if slug == 'features':
            anchor = re.search('<h2 id="custom-world">.*?</h2>', body).end()
        elif slug == 'tradeskills':
            anchor = body.index('<h2 id="quested-crafted-armor">')
            page['summary'] = 'Make Ascended cultural armor and Prismatic scales. Use stacked ingredients and Craft All.'
            page['keywords'] += ['Imbued Field Plate Girdle', 'Imbued Diamond', 'Mithaniel Marr']
        else:
            anchor = 0
        page.update(body=body[:anchor]+content+body[anchor:], updated=date, reviewed_at=date)
        page['keywords'].append('cultural armor')
        page['sources'].append('docs/releases/cultural-armor-20261221/README.md')
        write(path, page)

if __name__ == '__main__':
    release, stage = map(Path, sys.argv[1:3])
    old = release / 'paired/wiki'
    manifest = release / '20261220-dragonstones-v1.tar.json'
    assert hashlib.sha256(manifest.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == 'f62936685d73c56da53d8e96c7a9527a2339671f4863ba6fc689ed4fb48c6365'
    assert all(sha(old / 'dist' / k) == v for k, v in read(manifest).items())
    assert not stage.exists()
    for directory in ('config', 'docs', 'server-mods', 'tools'):
        shutil.copytree(old.parent / directory, stage.parent / directory)
    shutil.copytree(old, stage, ignore=shutil.ignore_patterns('__pycache__', 'dist'))
    update(stage)
    write(stage / 'articles/changes.json', article.article())
    if '--mirror' in sys.argv:
        update(root / 'wiki')
