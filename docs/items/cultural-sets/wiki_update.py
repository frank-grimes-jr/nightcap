"""Stage the player guide against the retained Loot Finder source and Git mirror."""
import json
import re
import hashlib
import shutil
import sys
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec

root = Path(__file__).resolve().parents[3]
read = lambda file: json.loads(file.read_bytes())
link = '<a href="tradeskills.html#cultural-sets">cultural armor sets</a>'


def write(file, data):
    file.write_bytes((json.dumps(data, indent=2, ensure_ascii=False)+'\n').encode())


def guide():
    lines = (root/'server-mods/code/zone/cultural_sets.h').read_text().splitlines()
    labels = dict(Heal='heal amount', Spell='spell damage', Strength='heroic STR', Clarity='mana per tick',
                  Regen='HP per tick', DoTCrit='% DoT crit', HealCrit='% heal crit', Leech='% melee lifetap')
    rows = []
    for line in lines:
        match = re.search(r'^\s*\{\d+, "([^"]+)", (.*)', line)
        if not match:
            continue
        cells = []
        for tier in match[2][1:-2].split('}}, {{'):
            effects = re.findall(r'E::(\w+), (\d+)',tier)
            cells.append(', '.join('Valor' if k=='Valor' else '+'+v+' '+labels.get(k,k) for k,v in effects).replace(' %','%'))
        assert len(cells)==4 and all(cells)
        rows.append('<tr><th>'+match[1]+'</th><td>'+'</td><td>'.join(cells)+'</td></tr>')
    assert len(rows)==15
    return """<h2 id="cultural-sets">Cultural armor sets</h2>
<p>Start with Basic armor for dungeon runs. Imbued pieces aim for tougher dungeons. Mastercrafted pieces come from the harder recipes with a lowest trivial of 275 or 335. They compete with early raid gear. All three use Ascended quality. You keep the better stats on an eligible Ascended piece you already own.</p>
<p>The Ascended Imbued Field Plate Girdle for Mithaniel Marr gives 28 AC, 60 HP and 50 mana. It adds 15 STR, 15 WIS, 5 heroic STR and 5 heroic WIS. It also gives 15 magic resist, 15 heal amount and 10 spell damage.</p>
<p>Wear two, four, six or eight eligible Ascended pieces dedicated to your deity. Mix armor lines freely. Count each position once, including both wrists together. The twelve unrestricted Imbued Cabilis pieces get improved stats without a deity bonus. Pieces in bags and training slots do not count.</p>
<p>Each column adds to the earlier columns. These are the values from level 45 onward, before caps. Passive bonuses scale with level below 45.</p>
<table><thead><tr><th>Deity</th><th>2 pieces</th><th>4 pieces</th><th>6 pieces</th><th>8 pieces</th></tr></thead><tbody>"""+''.join(rows)+"""</tbody></table>
<p>Valor has a 6% chance to heal you after you survive an NPC melee hit. It restores 2 HP per level up to 120 before modifiers, at most once every 12 seconds in the same zone. Spells, ranged hits and pet hits do not trigger it.</p>
<h3 id="kunark-cultural">Upgrade Mastercrafted armor in Kunark</h3>
<p>At level 60 with Kunark unlocked, socket a trophy from one of the six Veeshan’s Peak dragons in your worn chest’s Type 22 slot. Any trophy quality works. Put a matching Prismatic Dragonstone in the Type 7 socket of each Mastercrafted piece you want to upgrade. Use Shelter, Pursuit or Insight for accessories, including belts. Use Bastion or Embers for armor.</p>
<p>Each qualifying position adds 25 HP and 2 AC, plus 20 mana if the piece has mana or 4 ATK otherwise. Both wrists share one bonus. The extra stats last while you wear the trophy and socketed gear. You can keep your regular gem and trophy effects. No new combine is needed.</p>"""


def update(wiki):
    blocks = {'tradeskills':guide(), 'features':f'<p>Wear {link} for bonuses from your deity at two, four, six and eight pieces.</p>',
              'equipment':f'<p>Mix matching {link}. Combine a Peak chest trophy with Prismatic Dragonstones to upgrade Mastercrafted gear at level 60.</p>',
              'index':f'<p>Plan your {link} and Kunark socket upgrades.</p>',
              'recent-changes':f'<h2 id="cultural-sets">December 21, 2026 · Cultural armor sets</h2><p>All 944 Ascended pieces gain stats. See the 15 deity bonuses and Kunark upgrades for {link}.</p>'}
    for slug,block in blocks.items():
        f = wiki/'articles'/(slug+'.json')
        data = read(f)
        if block in data['body']:
            continue
        body = data['body']
        pos = body.index('<h2 id="quested-crafted-armor">') if slug=='tradeskills' else body.index('<p>Smiths and tailors') if slug=='features' else 0
        data['body'] = body[:pos]+block+body[pos:]
        data.update(updated='2026-12-21',reviewed_at='2026-12-21')
        data['sources'].append('docs/items/cultural-sets/README.md')
        data['keywords'] += ['cultural sets','Mastercrafted','deity bonuses']
        write(f,data)
    f = wiki/'changes/topics.json'
    txt = f.read_text(encoding='utf8')
    old = 'Selected smithing and tailoring recipes give Ascended armor directly. Pieces you already own keep their quality.'
    new = 'Selected recipes award Ascended armor. Wear matching deity pieces for set bonuses. Peak trophies and Dragonstones upgrade Mastercrafted pieces.'
    assert old in txt or new in txt
    f.write_bytes(txt.replace(old,new).encode())
    spec = spec_from_file_location('article', wiki/'changes/article.py')
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    write(wiki/'articles/changes.json',module.article())


if __name__ == '__main__':
    base,changes,stage = map(Path,sys.argv[1:4])
    old = base/'candidate/wiki'
    manifest = read(base/'production/20261221-loot-filters-v2.tar.json')
    assert len(manifest)==950 and all(hashlib.sha256((old/'dist'/k).read_bytes()).hexdigest()==v for k,v in manifest.items())
    if not stage.exists():
        shutil.copytree(old.parent,stage,ignore=shutil.ignore_patterns('dist','__pycache__'))
        shutil.copytree(changes,stage/'wiki/changes',ignore=shutil.ignore_patterns('__pycache__'))
    update(stage/'wiki')
    if '--mirror' in sys.argv:
        update(root/'wiki')
