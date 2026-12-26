"""Build first-class system guides from the maintained reference sections.

Old links still point at the complete articles. Centralize prose and numbers so
edits in tradeskills, equipment, etc. also update these shorter reading paths.
"""
import cultural_guide
import html
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
# slug, title, category, short answer, source sections, related links.
TOPICS = [
    ('classes','Choosing three classes','Character',
     'Keep your first class. Hail the Ancient Chronicler in the East Commonlands tunnel to add two different classes.',
     'multiclass:three-classes,class-display,equipment-access,earned-skills,skill-buttons,cairnwright',
     'spells alternate-advancement pets build-lab'),
    ('alternate-advancement','Alternate Advancement','Character',
     'At 0% AA, keep full leveling experience and earn two AA per level of eligible experience. Solo self-found characters earn no passive AA.',
     'multiclass:passive-abilities,alternate-abilities,recommended-aa,mastery-access,class-ranks,glyphs,quick-buff-hotkey',
     'solo-self-found classes item-training'),
    ('solo-self-found','Solo self-found','Character',
     'You can play solo without the permanent oath. Read the restrictions before you choose walk alone.',
     'multiclass:solo-self-found', 'alternate-advancement multiclass'),
    ('spells','Spells and disciplines','Character',
     'Check the required level for each class you hold. Search for a spell to compare its class levels and find linked scrolls.',
     'multiclass:spell-access,learning-tomes combat:spell-gems,casting,melee-casting,fast-heals',
     'kunark-classes classes combat'),
    ('buffs','Buffs and recovery','Character',
     'Hail Matron Restora for free buffs in the tunnel. Check the limits on temporary effects and Quick Buff.',
     'tunnel:blessings combat:buffs,blessing-repair,quick-buff-hotkey,death-recovery,death-exp',
     'tunnel combat'),
    ('heroic-stats','Heroic stats and caps','Equipment',
     'Check the bonuses on your character after you change equipment. A higher cap helps only when you have enough of the stat.',
     'equipment:hunt-sockets,zone-forge,augment-description-correction combat:heroic-defense,gear-defense',
     'augments equipment combat'),
    ('equipment-quality','Equipment quality','Equipment',
     'Keep matching copies of eligible gear. Three identical Normal items can make one Polished item.',
     'equipment:item-name-colors,item-tiers,eligibility,quest-ingredients item-upgrades:recipes,requirements',
     'item-upgrades item-training zone-hunt'),
    ('item-training','Item training and Power Source','Equipment',
     'Train an eligible loose item with combat XP. Check its progress with #itemxp. Item Attunement permanently spends all unspent AA in one click.',
     'item-upgrades:power-source-training,attunement,consume-item,trophies',
     'item-upgrades augments'),
    ('raid-trophies','Raid trophies','Equipment',
     'Wear one trophy in a Type 22 chest socket. Train the loose trophy in Power Source. Reforging and #zoneforge do not upgrade trophies.',
     'item-upgrades:trophies kunark-raids:trophies',
     'classic-raid-augments kunark-raids augments'),
    ('augments','Augment progression','Equipment',
     'Hunt higher-level enemies for a new Type 7 gem family. Train a loose gem or combine copies to raise its quality within that family.',
     'type-7-augments:fit,upgrade zone-hunt:sockets,forging item-upgrades:trophies',
     'type-7-augments zone-hunt raid-trophies item-training cultural-armor'),
    ('cultural-armor','Cultural armor','Equipment',
     'Craft Basic, Imbued or Mastercrafted armor. Compare the recipe grades and find the ingredients.',
     'tradeskills:cultural-sets', 'augments tradeskills raid-trophies'),
    ('ornaments','Equipment ornaments','Equipment',
     'Change the appearance of eligible equipment. Match the ornament to its socket and equipment position.',
     'equipment:ornament-artisan','equipment augments'),
    ('inventory','Bags, sorting and selling','Equipment',
     'Put the Sale Satchel in your first general slot. Matching stacks in regular inventory fill first. Check the satchel before selling.',
     'equipment:bags,bag-sorting,selling,reliquary', 'advanced-loot trading'),
    ('trading','Trading and the player bazaar','World',
     'Check offers in the tunnel, compare prices and trade with players.',
     'tunnel:market,player-bazaar equipment:free-trade', 'tunnel inventory'),
    ('recall','Recall and return travel','World',
     'Use Nightcap Recall to return to the East Commonlands tunnel from level 1. Your bind point stays the same.',
     'travel:recall,waypoint-travel,saved-npc-home', 'travel waypoints tunnel'),
    ('raids','Raid progression','Adventuring',
     'Choose Raid for boss objectives. Grind enemies respawn. Grind kills give no credit for either expansion quest.',
     'dungeon-modes:modes,credit,rewards,recovery combat:death-touch,finishing-attacks',
     'personal-progression classic-raid-augments kunark-raids dungeon-modes'),
]
GROUPS = [
    ('Your character','classes multiclass alternate-advancement solo-self-found spells combat buffs pets titles'),
    ('Equipment and crafting','augments type-7-augments cultural-armor item-training item-upgrades equipment-quality heroic-stats ornaments equipment tradeskills'),
    ('Dungeons and adventures','zone-hunt dungeon-modes raids raid-trophies classic-raid-augments adventure-journal ascension camil-vigil ashen-compact'),
    ('Travel and services','tunnel recall waypoints travel trading inventory advanced-loot commands launcher'),
    ('Classic to Velious','personal-progression velious kunark kunark-classes kunark-travel kunark-epics kunark-equipment kunark-raids kunark-archaeologist'),
]
NAV = [('index','Start here'),('systems','Systems'),('augments','Augments'),
       ('cultural-armor','Cultural armor'),('search','Database'),('recent-changes','Updates')]
SPECIAL = {
'augments': """<table class="paths"><thead><tr><th>Family</th><th>Quality path</th><th>Upgrade method</th></tr></thead><tbody>
<tr><th><a href="type-7-augments.html">Type 7 gems</a></th><td>Original → Polished → Exalted → Ascended</td><td>Power Source XP or matching copies in the Reforging Box. Use 3, then 4, then 4.</td></tr>
<tr><th><a href="zone-hunt.html">Type 22 Hunt augments</a></th><td>Base → Polished → Exalted → Ascension</td><td>Train eligible rewards or use <code>#zoneforge</code> with 3, then 4, then 4 matching copies.</td></tr>
<tr><th><a href="raid-trophies.html">Type 22 chest trophies</a></th><td>Original → Polished → Exalted → Ascended</td><td>Train the loose trophy in Power Source. The Reforging Box and Consume Item do not upgrade trophies.</td></tr>
</tbody></table><p class="key-rule">Finish the quality before you socket a gem or trophy. Inserting it can lose partial XP. Check <code>#itemxp</code> first.</p>
<h2 id="level-path">How the gems change with enemy level</h2>
<p>Hunt for <a href="type-7-augments.html#level-1">Quartz at 1</a>, <a href="type-7-augments.html#level-15">Jasper at 15</a>, <a href="type-7-augments.html#level-30">Jade at 30</a> or <a href="type-7-augments.html#level-45">Sapphire at 45</a>.</p>
<p>In Kunark, <a href="type-7-augments.html#level-55">Opals</a> start at 55. Find <a href="type-7-augments.html#level-60">Dragonstones</a> in the original Veeshan’s Peak at 60. Training a Quartz never makes a Jasper.</p>
<p><a href="search.html?kind=item&amp;gem=1">Find a gem by equipment position</a>. Compare <a href="search.html?q=Prismatic+Dragonstone">Dragonstones</a> or <a href="search.html?q=Frostbound+Pearl">Frostbound Pearl</a> across all four qualities. See the separate <a href="tradeskills.html#prismatic">level 50 scale recipes</a>.</p>
<p>For the level 60 armor bonus, see <a href="cultural-armor.html#kunark-cultural">how the Type 7 gem and Type 22 trophy work together</a>.</p>""",
'spells':'<p><a href="search.html?kind=spell">Browse spells by class</a></p>',
}
# The one-line definition is also the system directory description. The
# comparison comes from the same rule as changes.html, before any details.
START = {
    'classes': ('Three classes', 'A class determines which skills, spells and equipment you can use.'),
    'alternate-advancement': ('Early AA', 'Alternate Advancement (AA) lets you spend experience points on permanent improvements and new abilities.'),
    'solo-self-found': ('Solo self-found', 'Solo self-found is an optional challenge for players who want to earn their own equipment and supplies.'),
    'spells': ('Spell access', 'Scrolls teach spells and songs. Tomes teach combat abilities called disciplines.'),
    'buffs': ('Lasting buffs', 'A buff is a beneficial spell effect. It can improve your defenses, damage or recovery.'),
    'heroic-stats': ('Focus and heroics', 'Heroic stats are extra attributes on equipment and augments. They can improve your defenses, healing or spell damage.'),
    'equipment-quality': ('Ordinary drops', 'Quality measures the strength of a particular item. The same piece can have several versions with different stats.'),
    'item-training': ('Training', 'Item training lets you improve gear you already own while you fight.'),
    'raid-trophies': ('Raid trophies', 'A raid trophy is an augment from a boss. Put one in a compatible chest piece to gain its bonuses.'),
    'augments': ('Type 7 gems', 'An augment adds bonuses to gear. Its type and equipment position must match a socket on the item.'),
    'cultural-armor': ('Cultural armor', 'Cultural armor is gear you craft in a local style, such as Freeport plate or Vale leather. Smiths use special forges. Tailors use sewing kits.'),
    'ornaments': ('Appearance', 'An ornament changes how a weapon or piece of armor looks. Your equipped item keeps its stats.'),
    'inventory': ('Sale Satchel', 'The Sale Satchel separates items you plan to sell from the gear and materials you want to keep.'),
    'trading': ('Player Bazaar', 'Use the Bazaar to buy and sell with players. Tunnel merchants also buy and sell limited stock.'),
    'recall': ('Nightcap Recall', 'Nightcap Recall is a free ability that takes you back to the East Commonlands tunnel.'),
    'raids': ('Private runs', 'A private dungeon gives you a separate copy of a zone. Choose a boss run or a place to fight returning enemies.'),
}


def introductions():
    rows = json.loads((ROOT/'changes/topics.json').read_bytes())
    comparisons = {(label, target):(original, custom) for group in rows.values()
                   for topics in group.values() for label,target,original,custom in topics}
    for slug,(label,definition) in START.items():
        # The class-training row has the same label as equipment training.
        choices = [value for (title,target),value in comparisons.items() if title == label and
                   (label != 'Training' or target.startswith('item-upgrades#'))]
        (original,custom), = choices
        base = 'Original EQ' if slug == 'cultural-armor' else 'Standard EQ'
        yield slug, (definition, '<dl class="eq-comparison">'
            f'<div><dt>{base}</dt><dd>{html.escape(original)}</dd></div>'
            f'<div><dt>Nightcap</dt><dd>{html.escape(custom)}</dd></div></dl>')


def section_links(body):
    links = [f'<a href="#{key}">{title}</a>' for key,title in
             re.findall(r'<h2 id="([^"]+)">([^<]+)</h2>', body)]
    if len(links) < 3:
        return ''
    return '<nav class="guide-links" aria-label="Guide topics">' + ''.join(links) + '</nav>'


def section(source, anchor, body):
    parts = re.split(r'(?=<h2 id=")', body)
    block, = [s for s in parts if s.startswith(f'<h2 id="{anchor}">')]
    if source=='kunark-raids' and anchor=='trophies':
        block = block.replace('id="trophies"', 'id="kunark-trophies"', 1)
    return block.replace('href="#', f'href="{source}.html#')


def articles(original):
    pages = {a['slug']:a for a in original}
    def links(slugs):
        return ' · '.join(f'<a href="{k}.html">{html.escape(pages[k]["title"])}</a>' for k in slugs.split())
    starts = dict(introductions())
    for slug,title,category,summary,groups,related in TOPICS:
        body = SPECIAL.get(slug,'')
        for group in groups.split():
            source, keys = group.split(':')
            for anchor in keys.split(','):
                body += section(source,anchor,pages[source]['body'])
        definition,comparison = starts[slug]
        sources = ['wiki/systems.py','wiki/changes/topics.json',groups]
        if slug == 'cultural-armor':
            body = cultural_guide.guide(body)
            sources.extend(['wiki/cultural_guide.py','wiki/cultural-examples.json'])
        else:
            body = section_links(body) + body
        pages[slug] = dict(slug=slug,title=title,summary=definition,body=comparison+body,category=category,
                           updated='2026-12-25',status='Reference',sources=sources,keywords=[summary])
    for slug,*_,related in TOPICS:
        pages[slug]['body'] += '<h2 id="next-guides">Related guides</h2><p>'+links(related)+'</p>'
        yield pages[slug]
    body = '<nav class="guide-links" aria-label="System categories">' + ''.join(
        f'<a href="#group-{i}">{html.escape(title)}</a>' for i,(title,_) in enumerate(GROUPS)) + '</nav>'
    body += '<p><a href="changes.html">Compare Nightcap rules with standard EQ</a> · <a href="features.html">Custom adventures and features</a> · <a href="all-pages.html">All guides</a></p>'
    for i,(title,slugs) in enumerate(GROUPS):
        body += f'<h2 id="group-{i}">{title}</h2><dl class="system-directory">'
        for k in slugs.split():
            body += f'<dt>{links(k)}</dt><dd>{html.escape(pages[k]["summary"])}</dd>'
        body += '</dl>'
    yield dict(slug='systems',title='Game systems',summary='Choose a system to see its rules, progression and examples.',
               body=body,category='Reference',status='Reference',updated='2026-12-25',sources=['wiki/systems.py'])


def sections(article):
    """Keep section targets with the guide. Include the full comparison rows."""
    if article['slug']=='changes':
        data = json.loads((ROOT/'changes/topics.json').read_bytes())
        return [[link.replace('#','.html#') if '#' in link else link+'.html', title, current]
                for group in data.values() for topics in group.values() for title,link,_,current in topics]
    if article['slug'].startswith(('item-','zone-')) or article['slug'] in ('index','recent-changes'):
        return []
    chunks = re.split(r'<(?:h[23]|details)\b[^>]*\bid="([^"]+)"[^>]*>(?:<summary>)?(.*?)</(?:h[23]|summary)>',
                      article['body'], flags=re.S)
    plain = lambda x: ' '.join(html.unescape(re.sub(r'<[^>]*>', ' ', x)).split())
    return [[article['slug']+'.html#'+k,plain(h),plain(text)[:420]]
            for k,h,text in zip(chunks[1::3],chunks[2::3],chunks[3::3]) if plain(text)]
