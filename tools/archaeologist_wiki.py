"""Generate a private quest guide on a copy of the reviewed public wiki stage."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from html import escape, unescape
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

if __package__:
    from . import kunark_archaeologist as content
else:
    import kunark_archaeologist as content

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [f'config/kunark-archaeologist/{name}.json' for name in ('quests', 'items', 'world')]
SLUG = 'kunark-archaeologist'
TITLE = 'Kunark Archaeologist'
LINK = f'<a href="{SLUG}.html">{TITLE}</a>'
DATE = '2026-12-20'
RELEASE = '20261219-reliquary-v1'
MANIFEST = '20e07db08c97a2d82578a227a033efec430197ccd901b358100c23482e9e0a78'
# The only reused reward. Base row in PEQ, checked December 20.
IVYSHAE = dict(classes=393, slots=24576, itemtype=0, hp=15, damage=15, delay=27, astr=5,
               asta=10, adex=5, mr=10, pr=10)
FACTION_NAMES = {248: 'Inhabitants of Firiona Vie', 312: 'Storm Guard', 313: 'Pirates of Gunthak',
                 318: 'Venril Sathir', 326: 'Emerald Warriors', 440: 'Cabilis Residents',
                 441: 'Legion of Cabilis', 444: 'Swift Tails', 445: 'Scaled Mystics'}
EFFECTS = {446: 'Siphon Life', 447: 'Drain Soul', 1801: 'Froglok Poison', 1812: "Nature's Wrath",
           1814: 'Sebilite Pox', 1815: 'Flames of Ro', 1819: 'Primal Essence', 2338: 'Improved Damage III'}
CLASSES = 'Warrior,Cleric,Paladin,Ranger,Shadow Knight,Druid,Monk,Bard,Rogue,Shaman,Necromancer,Wizard,Magician,Enchanter,Beastlord,Berserker'
BONUSES = ('hp', 'mana', 'endur', 'ac', 'astr', 'asta', 'adex', 'aagi', 'awis', 'aint', 'acha', 'mr', 'fr', 'cr', 'dr', 'pr')
TITLES = ('<p>Complete any one of the ten quests to earn the <strong>Kunark Archaeologist</strong> suffix. '
          'Each character can earn it. The server announces the first completion of each quest.</p>')


def read(path):
    return json.loads(path.read_bytes())


def table(headings, rows):
    header = ''.join(f'<th scope="col">{label}</th>' for label in headings)
    cells = ''.join('<tr><th scope="row">'+row[0]+'</th><td>'+'</td><td>'.join(row[1:])+'</td></tr>'
                    for row in rows)
    return f'<table><thead><tr>{header}</tr></thead><tbody>{cells}</tbody></table>'


def classes(value):
    return ', '.join(label for i, label in enumerate(CLASSES.split(',')) if int(value) & (1 << i))


def reward_article(quest, name, data):
    item = {key.lower(): value for key, value in data.items()}
    if item['id'] == 6287:
        item = {**IVYSHAE, **item}
    types = {0: '1H Slashing', 1: '2H Slashing', 3: '1H Blunt', 8: 'Shield'}
    slots = {8192: 'Primary', 16384: 'Secondary', 24576: 'Primary or Secondary'}
    stats = [('Item ID', str(item['id'])), ('Type', types[item['itemtype']]), ('Slot', slots[item['slots']]),
             ('Matching classes', classes(item['classes'])), ('Race', 'All playable races')]
    if item.get('reqlevel'):
        stats.append(('Required level', str(item['reqlevel'])))
    if item.get('damage'):
        stats.extend([('Damage', str(item['damage'])), ('Delay', str(item['delay']))])
    for kind, label in (('proc', 'Combat effect'), ('click', 'Click effect'), ('focus', 'Focus effect')):
        if item.get(kind+'effect'):
            text = escape(EFFECTS[item[kind+'effect']])
            if item.get(kind+'level2'):
                text += f" at level {item[kind+'level2']}"
            if kind == 'click':
                text += f", {item['casttime']/1000:g} seconds to cast"
            stats.append((label, text))
    for key in BONUSES:
        if item.get(key):
            label = key[1:] if key.startswith('a') and key != 'ac' else key
            stats.append((label.upper(), str(item[key])))
    body = (f'<p>Complete <a href="{SLUG}.html#q-{quest["id"]}">{escape(quest["name"])}</a> '
            f'to get {escape(name)}. Each character can receive this reward once.</p>'
            '<h2 id="stats">Base equipment</h2>'+table(('Property', 'Value'), stats)
            +f'<p>See all ten <a href="{SLUG}.html#rewards">quest rewards</a>.</p>')
    return dict(slug=f'item-{item["id"]}', title=name, category='Equipment',
                summary='Quest reward from '+quest['name']+'.', body=body)


def display(name):
    return name.lstrip('#').replace('_', ' ').strip().replace('Auralines Echo', "Auraline's Echo")


def location(npc, zones):
    zone = npc['zone']
    label = escape(zones[zone])
    if zone not in ('kedge', 'hole'):
        label = f'<a href="kunark-travel.html#loc-{zone}">{label}</a>'
    coords = ', '.join(f'{npc[a]:.1f}' for a in 'yxz')
    return f'{escape(display(npc["name"]))}<br>{label}<br><code>{coords}</code>'


def guides(plan, items, world, travel):
    zones = {z: unescape(n) for z, n in re.findall(r'<h3 id="loc-([a-z]+)">([^<]+)</h3>', travel)}
    zones.update(kedge='Kedge Keep', hole='The Hole')
    by_id = {row['id']: row for row in world['npcs'] if row['role'] == 'quest'}
    npcs = {key: by_id[n] for key, n in content.NPC_IDS.items()}
    recipes = {r['give']: r for r in plan['recipes']}
    rewards, sections, directory = [], [], []
    starts = defaultdict(list)

    def item_name(name):
        row = items[name]
        return escape(content.ALIASES.get(name, row.get('Name', name)))

    for quest in plan['quests']:
        starter = npcs[quest['start']]
        name = escape(quest['name'])
        anchor = f'q-{quest["id"]}'
        reward = quest['steps'][-1]['give']
        page = reward_article(quest, reward, items[reward])
        rewards.append(page)
        starts[starter['zone']].append(f'<a href="{SLUG}.html#{anchor}">{name}</a>')
        directory.append((f'<a href="#{anchor}">{name}</a>', location(starter, zones),
                          f'<a href="{page["slug"]}.html">{item_name(reward)}</a>'))
        pickups, rows = {}, []

        def ingredients(names):
            for key in names:
                if key in world['drops']:
                    pickups[key] = world['drops'][key]
            return '<br>'.join((f'{count} × ' if count > 1 else '')+item_name(key)
                               for key, count in Counter(names).items())

        for step in quest['steps']:
            for key in step['take']:
                if key in recipes:
                    recipe = recipes[key]
                    rows.append(('Combine in '+item_name(recipe['container']), ingredients(recipe['take']),
                                 item_name(key)))
            rows.append((location(npcs[step['npc']], zones), ingredients(step['take']), item_name(step['give'])))
        section = f'<h2 id="{anchor}">{name}</h2>'
        if quest.get('offer'):
            section += (f'<p>Say <strong>assistance</strong> to {escape(display(starter["name"]))} '
                        f'for the {item_name(quest["offer"])}.</p>')
        if quest['start'] == 'Kaelana':
            section += ('<p>Use the Ancient Blade from Iryal. Other blades with the same name do not work. '
                        'If you gave Kuughrak the journal, make another one for Kaelana.</p>')
        section += table(('NPC or container', 'Give or combine', 'Receive'), rows)
        sources = [(item_name(k), '<br>'.join(sorted({escape(display(d['name']))+' in '+escape(zones[d['zone']])
                                                     for d in drops}))) for k, drops in sorted(pickups.items())]
        if sources:
            section += '<details><summary>Where to find the items</summary>'+table(('Item', 'Source'), sources)+'</details>'
        standings = []
        for key in dict.fromkeys(s['npc'] for s in quest['steps']):
            values = content.FACTIONS.get(key, [])
            if values:
                effects = '<br>'.join(f'{FACTION_NAMES[faction]} {amount:+d}' for faction, amount in values)
                standings.append((escape(display(npcs[key]['name'])), effects))
        if standings:
            section += ('<details><summary>Faction changes</summary>'
                        +table(('NPC', 'Base change per exchange'), standings)+'</details>')
        sections.append(section)

    if len({p['slug'] for p in rewards}) != 10 or len(rewards) != 10:
        raise ValueError('Expected ten distinct quest rewards')
    intro = ('<p>First, complete <a href="personal-progression.html">The Road to Kunark</a> on this character.</p>'
             +TITLES+'<p>Choose the suffix in the <a href="titles.html#archaeology">Titles window</a>.</p>'
             '<h2 id="rewards">Choose a reward</h2>'
             '<p>Any class or race can finish each quest once for an item and experience. The quests have no faction requirement. '
             'Check the faction changes before you give items to an NPC.</p><p>'
             'Select an item to check its <a href="equipment.html">equipment restrictions</a>. '
             'For equipment, one of your classes must match.</p>'
             '<p>Use <code>/loc</code> to compare your position with the coordinates in Y, X, Z order.</p>'
             +table(('Quest', 'Where to start', 'Reward'), directory)
             +'<h2 id="instructions">How to use the tables</h2>'
             '<p>Meet each NPC in the public zone. Hail the NPC for clues and your completion count. '
             'If the suffix is missing after a completed quest, hail a researcher again.</p>'
             '<p>Clear your cursor. Remove augments. Give all items in a row together, without coins or extra items. '
             'Keep the items you receive for later steps.</p>'
             '<p>For a combine, put the listed items in the specified container. Use <strong>Experiment</strong>. '
             'Each quest that uses the journal needs its own copy.</p>')
    guide = dict(slug=SLUG, title=TITLE, category='Quests', summary='Ten quests in Firiona Vie, The Overthere and Cabilis.',
                 body=intro+''.join(sections))
    return [guide, *rewards], starts


def overlay(articles, plan, items, world):
    """Keep operational status in source metadata only."""
    def article(slug):
        return read(articles / f'{slug}.json')

    travel = article('kunark-travel')
    pages, starts = guides(plan, items, world, travel['body'])
    for page in pages:
        if (articles / (page['slug']+'.json')).exists():
            raise ValueError('Existing guide or reward page '+page['slug'])
        page.update(status='Not released', sources=SOURCES)

    def insert(slug, anchor, before):
        row = article(slug)
        if row['body'].count(anchor) != 1 or SLUG+'.html' in row['body']:
            raise ValueError('Review predecessor for '+slug)
        row['body'] = row['body'].replace(anchor, before+anchor)
        pages.append(row)

    insert('index', '<a href="kunark-epics.html">Epic quests</a>', LINK+' · ')
    insert('features', '<h2 id="custom-builds">',
           f'<p>Earn a permanent suffix from the ten {LINK} quests. Each quest also gives an equipment reward.</p>')
    insert('kunark', '<section class="k-panel"><h3><a href="kunark-equipment.html">',
           f'<section class="k-panel"><h3>{LINK}</h3><p>Find ten quests, their starting locations and equipment rewards.</p></section>')
    insert('kunark-equipment', '<h2 id="armor">',
           f'<p>Compare the <a href="{SLUG}.html#rewards">ten Archaeologist rewards</a> before you choose a quest.</p>')
    insert('titles', '<h2 id="relic-titles">', '<h2 id="archaeology">Kunark Archaeologist</h2>'
           +TITLES+f'<p>See the <a href="{SLUG}.html">quest list</a> for starting locations and rewards.</p>')
    insert('commands', '<h2 id="power-source-training">',
           f'<p>Hail a {LINK} researcher or say <strong>progress</strong> to see your completion count.</p>')
    insert('recent-changes', '<h2 id="relic-hunts">',
           f'<h2 id="archaeology">December 20, 2026 - Kunark Archaeologist</h2>'
           f'<p>Find ten <a href="{SLUG}.html">quests and rewards</a> in Firiona Vie, The Overthere and Cabilis.</p>'+TITLES)
    for zone, links in starts.items():
        marker = f'<h3 id="loc-{zone}">'
        if travel['body'].count(marker) != 1:
            raise ValueError('Missing or ambiguous travel section for '+zone)
        i = travel['body'].index('</h3>', travel['body'].index(marker))+5
        links_html = '<div class="k-links">'+''.join(links)+'</div>'
        travel['body'] = travel['body'][:i]+'<p>Archaeologist quests</p>'+links_html+travel['body'][i:]
    pages.append(travel)
    for page in pages:
        page['updated'] = DATE
        page['sources'] = list(dict.fromkeys(page['sources'] + SOURCES +
                               ['server-mods/plugins/kunark_archaeologist.pl', 'tools/kunark_archaeologist.py']))
        if page['slug'].startswith('item-'):
            page['sources'].append('docs/releases/equipment-race-policy-20261016/README.md')
        if page['slug'] == 'titles':
            page['body'] = page['body'].replace('Earn these 77 cosmetic titles', 'Earn the 77 core cosmetic titles')
        text = json.dumps(page, ensure_ascii=False, indent=2)+'\n'
        (articles / (page['slug']+'.json')).write_bytes(text.encode())
    # The reviewed predecessor exposes two internal labels on Combat and
    # in search. Keep the encounter's provisional scope in player language.
    combat = article("combat")
    for old, new in (("For this QA pass, check the button", "Check the button"),
                     ("The QA encounter puts Cazic Thule at", "In this test encounter, Cazic Thule is")):
        if combat["body"].count(old) != 1:
            raise ValueError("Review current Combat wording")
        combat["body"] = combat["body"].replace(old, new)
    combat["updated"] = DATE
    (articles / "combat.json").write_bytes((json.dumps(combat, ensure_ascii=False, indent=2)+"\n").encode())
    return {p['slug'] for p in pages} | {"combat"}


def build(wiki):
    subprocess.run([sys.executable, '-X', 'utf8', '-B', 'build.py'], cwd=wiki, check=True)
    out = wiki/'dist'
    return {p.relative_to(out).as_posix(): sha256(p.read_bytes()).hexdigest()
            for p in out.rglob('*') if p.is_file()}


def stage(source, destination):
    source = source.resolve()
    destination = destination.resolve()
    if (source.name != 'wiki' or source.parent.name != 'stage'
            or destination.is_relative_to(source.parent) or destination.exists()):
        raise ValueError('Expected a reviewed stage/wiki and a new, separate destination')
    raw = (source.parent.parent/(RELEASE+'.tar.json')).read_bytes()
    if sha256(raw.replace(b'\r\n', b'\n')).hexdigest() != MANIFEST:
        raise ValueError('Review the new predecessor first')
    expected = json.loads(raw)
    shutil.copytree(source.parent, destination, ignore=shutil.ignore_patterns('.git', 'dist', '__pycache__'))
    wiki = destination/'wiki'
    if build(wiki) != expected:
        raise ValueError('Predecessor does not reproduce its published manifest')
    data = content.load()
    content.validate(*data)
    changes = overlay(wiki/'articles', *data)
    result = build(wiki)
    changed = {key for key in expected.keys() | result.keys() if result.get(key) != expected.get(key)}
    if changed != {slug+'.html' for slug in changes} | {'all-pages.html', 'search-index.json', 'sitemap.xml'}:
        raise ValueError('Unexpected output changes '+str(sorted(changed)))
    print(json.dumps(dict(base=RELEASE, original=len(expected), total=len(result), changed=sorted(changed)), indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Retained release stage/wiki')
    parser.add_argument('destination', type=Path, help='New private directory for this build only')
    args = parser.parse_args()
    stage(args.source, args.destination)
