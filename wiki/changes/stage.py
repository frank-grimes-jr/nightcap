"""Prepare a new, private wiki tree from the verified Reliquary release. No upload."""
import argparse
import json
from pathlib import Path
import re
import sys

from article import DATE, install

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import archaeologist_wiki
import fiery_defender_wiki
import hate_grind_guide
import kunark_hole_guide
import kunark_travel_wiki
import tunnel_market_wiki


def edit(slug, body):
    # These drafts were written against different predecessors. Keep every old bookmark.
    body = body.replace('<strong>Test feature.</strong> ', '')
    body = body.replace('Play Hailstone preview', 'Hailstone').replace('same preview client', 'same Hailstone client')
    if slug == 'index':
        # The two camp notices belong with the detailed quest, not above Start here.
        body = body.replace(hate_grind_guide.NOTE, '')
        body = re.sub(r'<p>The public version of <a href="travel.html#public-hole">.*?</p>', '', body)
        body = body.replace('<li><a href="getting-started.html">',
            '<li><a href="changes.html">Changes</a> — Compare Nightcap with standard RoF2 by topic.</li>'
            '<li><a href="getting-started.html">')
    if slug == 'features':
        body = ('<p>See <a href="changes.html">Changes</a> for a comparison with standard RoF2 by category.</p>' + body)
        body = body.replace('<li id="combat">',
            '<li><a href="combat.html#twin-grip">Twin Grip</a> lets a Berserker wield two two-handed weapons.</li>'
            '<li><a href="multiclass.html#safe-fall">Safe Fall</a> works from any class slot.</li>'
            '<li id="combat">')
        body = body.replace('Backstab can use a one-handed piercing weapon in either hand.',
                            'Use either hand for Backstab, including a valid Twin Grip pair.')
        body = body.replace('<li id="reforging">',
            '<li><a href="equipment.html#bag-sorting">Sort carried bags</a> by category and name.</li>'
            '<li><a href="item-upgrades.html#attunement">Item Attunement</a> spends all unspent AA points at once.</li>'
            '<li id="reforging">')
    if slug == 'getting-started':
        body = '<p><a href="changes.html">Compare the Nightcap rules with standard RoF2.</a></p>' + body
    if slug == 'multiclass':
        body = body.replace('<h2 id="skill-buttons">',
            '<h2 id="safe-fall">Safe Fall</h2><p>Monks learn Safe Fall at level 1, Rogues at level 10 and Bards at level 20. '
            'Any class slot qualifies. Safe Fall works automatically. A long fall can still hurt you.</p>'
            '<p>A fall that would cause damage can improve your skill, even when you prevent all the damage.</p><h2 id="skill-buttons">')
        body = body.replace('The released catalog contains 1,845 allowed ranks across 489 ability lines, up by 676 ranks.',
            'The available ranks depend on your progress. Some rewards require a trial, faction standing, a book or a scroll.')
        body = body.replace('These installed effects remain under live gameplay and balance Play. ', '')
        body += ('<p>See <a href="combat.html#twin-grip">Twin Grip</a> for Berserker weapons. '
                 '<a href="item-upgrades.html#attunement">Item Attunement</a> spends all unspent points on one training item.</p>')
    if slug == 'combat':
        body = body.replace('<h2 id="backstab-weapons">', '''<h2 id="twin-grip">Berserker Twin Grip</h2>
<p>From level 1, a Berserker in any slot can buy Twin Grip for 9 AA points. Equip two two-handed melee weapons. Each must qualify for Primary.</p>
<p>Equip Primary first. Drag the second weapon to Secondary. Each keeps its two-handed skill and its own attack timer. A valid pair grants Dual Wield automatically.</p>
<p>Remove Secondary before equipping a shield, changing an epic grip or using a bandolier. See <a href="commands.html#twingrip">#twingrip</a> for the optional command.</p>
<h2 id="backstab-weapons">''')
        body = body.replace('Equip a one-handed piercing weapon.',
            'Train Rogue Backstab. Equip a one-handed piercing weapon or a legal Twin Grip pair. '
            'One-handed piercers use 125% of ordinary Backstab base damage. '
            'With Twin Grip, two-handed piercers use 140% and two-handed slashing or blunt weapons use 75%.')
        body = body.replace('Minor Healing and Light Healing gain at least one healing point per effective Heal Amount on an original cast.',
            'For an original cast, Minor Healing gets at least 100% of your effective Healing Amount. Light Healing gets at least 125%.')
        body = body.replace('Train Channeling and avoid movement while casting; stuns and melee hits can still interrupt you.',
            'Ordinary melee hits cannot interrupt an eligible direct heal from a spell gem. This includes direct group and pet heals. '
            'Movement, stuns and silence can still interrupt you. Other spells keep their usual Channeling checks.')
        body = body.replace('In this test encounter, Cazic Thule is', 'Cazic Thule is')
        for sentence in ('Encounter balance remains under Play.', 'Death and reconnect Play is still ongoing.',
                         'These custom effects remain under live balance Play.', 'Combat frequency and multiclass balance remain under.'):
            body = body.replace(sentence, '')
        body += '''<h2 id="heroic-defense">Heroic Strength and shields</h2>
<p>Heroic Strength adds armor class after the mitigation cap. You keep this benefit without a shield. A shield also protects eligible armor class from the shield and its augments.</p>
<h2 id="recovery">Recovery after combat</h2>
<p>Fast recovery has no extra delay after ordinary fights or raids. The minimum fast recovery rates for HP and mana increase by 10% when you qualify.</p>
<p>See <a href="multiclass.html#safe-fall">Safe Fall</a> for automatic protection when you land.</p>'''
    if slug == 'equipment':
        body = body.replace('Exact stats and chapters</a>.; harder endgame loot remains worthwhile.', 'Exact stats and chapters</a>.')
        body = body.replace('Scope and .', '')
        body = body.replace('This Paladin helm covers your face with a silver mask. A gold sun marks the brow between two shorter wings.',
            'This Paladin helm has an open face and a short gold nose guard. White feathers curve above the silver crown.')
        body += '''<h2 id="bag-sorting">Sort carried bags</h2>
<p>Empty your cursor. Finish combat, casting, looting and trading. Type <code>#sortbags</code>.</p>
<p>Ordinary bags share one sort order by category and name. Size limits still apply. Stacks stay separate. The command skips specialized bags, the Sale Satchel and the Reliquary.</p>
<h2 id="distiller">Remove an augment</h2>
<p>Buy a Perfected Augmentation Distiller from Della at Jewelcrafting Supplies in the tunnel. Empty your cursor. Select Remove to retrieve the augment and keep the equipment.</p>
<h2 id="guise">Guise of the Deceiver</h2>
<p>Each fresh ghoul assassin in Lower Guk has a separate 20% chance to carry the Guise. All classes and races can use the Dark Elf illusion at all four qualities.</p>
<p>See <a href="combat.html#twin-grip">Twin Grip</a> for two-handed weapon pairs and <a href="dungeon-modes.html#sockets">dungeon equipment</a> for socket types.</p>'''
    if slug == 'item-upgrades':
        body = body.replace('On the paired RoF2 QA client, the slot should update while you stay in the zone when the whole percentage or quality changes.',
                            'The display updates when the whole percentage or quality changes.')
        body += '''<h2 id="attunement">Item Attunement</h2>
<p><strong>One click permanently spends all unspent AA points. There is no confirmation.</strong></p>
<p>Place an eligible item in the Power Source slot. Check <code>#itemxp</code> first. Choose Item Attunement under General in Alternate Advancement to convert your points to training experience.</p>
<p>Each point gives the experience required for one AA point at full allocation at your current level. You lose any excess at the last quality. Class and AA refunds do not return these points.</p>
<p>An empty slot, an ineligible item or a fully trained item costs nothing. Training through combat does not spend AA points.</p>'''
    if slug == 'tradeskills':
        body = body.replace('The separate finished cultural-armor output proposal is.', '')
        body += '''<h2 id="prismatic">Prismatic scales</h2>
<p>Combine one dragon scale and one gem in a Jeweler’s Kit. Each combine consumes both items and gives one Normal level 50 augment without a failure roll.</p>
<ul><li>Healing uses White Dragon Scales and a Black Sapphire.</li><li>Magic uses Red Dragon Scales and a Fire Emerald.</li><li>Dodging uses White Dragon Scales and a Star Ruby.</li></ul>
<p>Use a type 7 socket on the head, arms, wrist, hands, chest, legs or feet.</p>'''
    if slug == 'dungeon-modes':
        body += '''<h2 id="sockets">Dungeon equipment sockets</h2>
<p>Shared rewards, final drops and expedition miniboss equipment use the following sockets. Existing copies also have these slots.</p>
<ul><li>Head, arms, hands, chest, legs and feet have types 7, 21 and 22.</li><li>Wrist items have types 7 and 21.</li><li>Other armor and jewelry have type 7.</li><li>Melee weapons and bows have types 4 and 20.</li></ul>'''
    if slug == 'commands':
        body = body.replace('<tbody>', '''<tbody><tr id="factions"><th scope="row"><code>#factions</code></th><td>See standings and bars. Use <code>#factions target</code> for an NPC or add a name to search.</td></tr>
<tr><th scope="row"><code>#sortbags</code></th><td>Sort <a href="equipment.html#bag-sorting">ordinary carried bags</a> by category and name.</td></tr>
<tr id="twingrip"><th scope="row"><code>#twingrip</code></th><td>Outside combat, move your second <a href="combat.html#twin-grip">Twin Grip</a> weapon between Secondary and your first general slot.</td></tr>''', 1)
    if slug == 'kunark-pal':
        body = body.replace('<h2 id="defender">Fiery Defender</h2>', '<h2 id="defender">Fiery Defender</h2>'
            '<p>Flames follow both edges in either <a href="equipment.html#paladin-weapon-grip">weapon grip</a>.</p>')
    if slug == 'tunnel':
        body = body.replace('The Commonlands bazaar is installed for Play with', 'The Commonlands bazaar supports')
        body = body.replace('The server update is installed. The owner confirmed the relocation, Commonlands visibility and Hate travel.', '')
        body = body.replace('The separate level-65/Planes of Power profile and its additional merchant stock remain staged. ', '')
        body = body.replace('Stock can run out; prices and earning rates remain part of balance Play.',
                            'Each <a href="tunnel.html#market">offer</a> is available for one trade.')
    if slug == 'pets':
        body = body.replace(' Lifecycle Play continues.', '').replace(' Start with inexpensive gear during Play.', '')
    if slug == 'recent-changes':
        body = history(body)
    return body


def history(body):
    body = body.replace(' Player QA is open.', '').replace('The QA build adjusts', 'This update adjusts')
    body = body.replace('Hailstone client preview', 'Hailstone client').replace(' button for live testing.', ' button.')
    body = body.replace('has a full mask and shorter wings.', 'has an open face and curved white wings.')
    body = body.replace('<h2 id="defender">Fiery Defender', '<h2 id="defender">December 18, 2026 - Fiery Defender')
    # Reconcile independent December drafts without changing any historical fragment.
    head, tail = body.split('<h2 id="recall-update">', 1)
    entries = {h.split('"')[1]:h for h in re.split('(?=<h2 id=")', head) if h.strip()}
    order = ['archaeology', 'relic-hunts', 'satchel-loot', 'market', 'dawn-mask', 'vigil-helm',
             'dragon-rewards', 'hate-grind', 'public-hole', 'defender', 'tunnel-routes']
    if set(entries) != set(order):
        raise ValueError('Review the latest guide dates')
    return ('''<h2 id="changes-guide">December 20, 2026 · Changes by category</h2>
<p>Compare <a href="changes.html">Nightcap and standard RoF2</a>. Start with <a href="changes.html#armor">Armor</a>, <a href="changes.html#weapons">Weapons</a>, <a href="changes.html#quests">Quests</a> or <a href="changes.html#inventory">Inventory</a>.</p>
<p>The guides also cover <a href="combat.html#twin-grip">Twin Grip</a>, <a href="item-upgrades.html#attunement">Item Attunement</a>, <a href="combat.html#fast-heals">direct heals</a> and <a href="equipment.html#bag-sorting">bag sorting</a>.</p>'''
            + ''.join(entries[k] for k in order) +
            '<h2 id="safe-fall">December 17, 2026 · Safe Fall</h2><p><a href="multiclass.html#safe-fall">Safe Fall</a> works with your second or third class.</p>'
            '<h2 id="recall-update">' + tail)


def prepare(wiki):
    install(wiki)
    for path in (wiki / 'articles').glob('*.json'):
        row = json.loads(path.read_bytes())
        body = edit(path.stem, row['body'])
        archaeology = 'config/kunark-archaeologist/quests.json' in row['sources']
        market = 'docs/economy/tunnel-market.md' in row['sources']
        if body == row['body'] and not (archaeology or market):
            continue
        if archaeology:
            row['sources'].append('docs/quests/kunark-archaeologist/production.json')
        if archaeology or market:
            row['status'] = 'Live testing'
        row.update(body=body, updated=DATE)
        row['sources'].append('docs/ops/wiki-changes.md')
        path.write_bytes((json.dumps(row, ensure_ascii=False, indent=2)+'\n').encode())


def stage(source, destination):
    # The Archaeologist builder checks both the predecessor digest and a fresh rebuild.
    archaeologist_wiki.stage(source, destination)
    wiki = destination / 'wiki'
    kunark_travel_wiki.update(wiki)
    fiery_defender_wiki.stage(wiki)
    kunark_hole_guide.stage_wiki(wiki)
    hate_grind_guide.stage(wiki)
    tunnel_market_wiki.update(wiki)
    prepare(wiki)
    result = archaeologist_wiki.build(wiki)
    print(f'Built {len(result)} files including Changes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    stage(args.source, args.destination)
