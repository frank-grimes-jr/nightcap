"""Apply the reviewed update to a fresh copy of the retained 20261220-changes-v1 wiki."""
import argparse
import json
from pathlib import Path
from article import article, DATE

HERE = Path(__file__).resolve().parent
MANA = ('Mana Burn/Blast/Blaze/Volatile Mana Blaze: spend 10/20/30/40% maximum mana; '
        'keep 4 damage per mana as a tuning choice.')
SCALE = ('Mana Burn, Blast and Blaze spend 10%, 20% and 30% of maximum mana. '
         'Volatile Mana Blaze spends 40%. Its three ranks deal 4, 4.4 and 4.8 damage per mana. '
         'All four attacks share ten ticks of target immunity.')
HEROICS = ('Each heroic INT point adds 0.1% direct damage. Each heroic WIS point adds 0.1% direct healing. '
           'These bonuses apply to eligible casts from spell gems and activated AA spells. '
           'They exclude procs, combat skills and periodic effects. Separate item bonuses still apply.')


def replace(text, before, after):
    if text.count(before) != 1:
        raise ValueError('Check the source before replacing ' + before[:70])
    return text.replace(before, after)


def navigation(root):
    path = root / 'build.py'
    code = path.read_text(encoding='utf8')
    old, = [line for line in code.splitlines() if line.startswith('        toc = ') and 'More topics' in line]
    code = replace(code, old, '''        toc = ''
        if len(headings) > 1:
            links = ''.join(f'<li><a href="#{anchor}">{html.escape(plain(title))}</a></li>'
                            for anchor, title in headings)
            toc = ('<details class="contents"><summary>On this page</summary>'
                   '<nav aria-label="On this page"><ol>' + links + '</ol></nav></details>')''')
    path.write_bytes(code.encode())
    path = root / 'assets/experience.css'
    css = replace(path.read_text(encoding='utf8'), '''@media(min-width:1280px) {
  .guide-page .reading-layout:has(.contents) { grid-template-columns: minmax(0,1fr) 200px; }
  .guide-page .contents { grid-column: 2; grid-row: 1; position: sticky; top: 100px; max-height: calc(100vh - 125px); overflow-y: auto; }
  .guide-page article { grid-column: 1; grid-row: 1; }
}
''', '')
    path.write_bytes(css.encode())
    with (root / 'assets/simple.css').open('ab') as css:
        css.write(b'\n' + (HERE / 'contents.css').read_bytes().replace(b'\r\n', b'\n'))


def update(root):
    directory = root / 'articles'
    data = {}

    def get(slug):
        if slug not in data:
            data[slug] = json.loads((directory / (slug + '.json')).read_bytes())
        return data[slug]

    def edit(slug, old, new):
        page = get(slug)
        page['body'] = replace(page['body'], old, new)

    def extend(slug, markup, first=False):
        page = get(slug)
        page['body'] = markup + page['body'] if first else page['body'] + markup

    if 'id="class-ranks"' in get('multiclass')['body']:
        raise ValueError('Start with an unmodified copy of 20261220-changes-v1')
    data['changes'] = article()
    for slug in ('multiclass', 'recent-changes'):
        edit(slug, MANA, SCALE)
    edit('multiclass', 'the existing three ranks of Mastery of the Past', 'all six ranks of Mastery of the Past')
    edit('multiclass', 'Ranks, prices and effects are unchanged. This AA reduces spell fizzles; it does not prevent melee interruptions.',
         'The six ranks prevent fizzles through spell levels 54, 56, 58, 62, 64 and 66. '
         'Ranks four through six cost five points each. Melee hits can still interrupt an ordinary cast.')
    edit('multiclass', 'This is a rank and access update. Some effects differ from THJ custom abilities, and fixed-damage executes and later free starter ranks remain restricted.',
         'See <a href="#class-ranks">class choices</a> and <a href="combat.html#finishing-attacks">finishing attacks</a>.')
    extend('multiclass', """
<h2 id="awareness">Situational Awareness</h2>
<p>Any class can buy five ranks under General. Each rank costs five points and adds 100 units of detection range.</p>
<p>Use Track or type <code>#awareness</code>. North is at the top. Each page lists up to eight NPCs.
Select a numbered link to track that NPC. You may also get a Find route.
See <a href="commands.html#awareness">tracking commands</a>.</p>
<h2 id="class-ranks">Class choices and AA ranks</h2>
<p>The December 5 catalog included 2,111 ranks across 573 ability families. That count includes special grants and purchases with charges.
Your three classes, prerequisites and earned rewards determine which ranks you can use.
A zero price on a special grant does not let you buy it.</p>
<ul>
<li><strong>Druid</strong> gains Pet Discipline, Suspended Minion, Persistent Minion, Pet Affinity, Companion’s Alacrity, Summon Companion, Companion’s Durability and Companion’s Agility.</li>
<li><strong>Bard</strong> gains Pet Affinity, Ingenuity and Extended Ingenuity. Troubadour’s Weapon Mastery is free and adds 10% physical skill damage.</li>
<li><strong>Bard and Beastlord</strong> can buy two Burst of Power ranks. Each costs eight points and adds five to the Triple Attack cap.</li>
<li><strong>Warrior and Paladin</strong> can buy Return Bash for 3, 6 and 9 points. The ranks increase riposte chance and give a 20%, 35% or 50% chance to bash on riposte.</li>
<li><strong>Warrior</strong> gains Fearless. Warrior, Monk and Berserker gain Steadfast Will. Rogue gains Strikethrough. Berserker gains Subtle Blows.</li>
<li><strong>Paladin, Ranger, Shadow Knight, Monk, Bard, Rogue and Beastlord</strong> gain Veteran’s Wrath. See <a href="combat.html#finishing-attacks">Combat Fury</a>.</li>
<li><strong>Beastlord</strong> gains Twincast and Group Shrink. Necromancer and Beastlord gain Second Wind Ward.</li>
<li><strong>Necromancer, Wizard, Magician and Enchanter</strong> gain Twinproc. A Magician can use <a href="pets.html#dimensional-armory">Dimensional Armory</a> at level 50.</li>
</ul>
<p>Mystical Attuning adds up to 25 buff slots. At level 50 that gives 40 before other bonuses. RoF2 holds up to 42 long buffs.</p>
<p>Abundant Healing can trigger on eligible instant beneficial spells from spell levels 30 through 75.
The five chances are 1%, 3%, 5%, 7% and 9%. Mana and spell requirements still apply.</p>
<p>Check the rank limit before you plan a purchase. Warder’s Alacrity and Elemental Alacrity each reach rank 11.
Hastened Deftdance reaches 4, Hastened Savage Spirit reaches 9 and Companion’s Agility reaches 6.
Harm Touch reaches 11, Lay on Hands reaches 12 and Chameleon Strike reaches 2.
Hunter’s Attack Power reaches 26. Its first three ranks are free.</p>
<h2 id="glyphs">Glyphs with one charge</h2>
<p>Each of the 13 purchased glyphs has one charge. A successful use spends it.
An interruption or rejected cast leaves it available. Buying the glyph again costs the original price and keeps the reuse timer.</p>
<p>Frantic Infusion needs at least one eligible pet to receive the buff.
<strong>Indeterminable Reward costs 25 AA points and gives no gameplay benefit.</strong> Casting it still spends the charge.</p>""")
    extend('commands', """
<h2 id="awareness">Track a nearby NPC</h2>
<p>Learn <a href="multiclass.html#awareness">Situational Awareness</a> first.
Type <code>#awareness</code> to open the list. Use <code>#awareness 2</code> for the second page.
Select a numbered link or type <code>#awareness target 1</code> to track contact 1.</p>
<p>For item progress, check <code>#itemxp</code> before you use <a href="item-upgrades.html#consume-item">Consume Item</a>.</p>""")
    extend('item-upgrades', """
<h2 id="consume-item">Consume Item</h2>
<p><strong>You lose the spare copy and its partial training progress.</strong> A bound spare also binds the result.
The item in Power Source keeps its partial progress.</p>
<ol><li>Place the item you want to improve in Power Source. Check <code>#itemxp</code>.</li>
<li>Put one spare from the same item family on your cursor.</li>
<li>Use the free Consume Item AA under General. The first copy on the cursor feeds the equipped item.</li>
<li>Check the new progress. Wait five seconds before you feed another copy.</li></ol>
<p>The four qualities count as 1, 3, 12 or 48 base copies. Two extra base copies make a fresh base item Polished.
Both items must meet the training rules. A spare with an augment, ornament, dye, evolution or other custom data cannot feed the item.</p>
<p>Check the ability name. <a href="#attunement">Item Attunement</a> spends all your unspent AA points instead.</p>""")
    extend('pets', """
<h2 id="dimensional-armory">Dimensional Armory</h2>
<p>At level 50 with Magician in any slot, use this free AA to summon a Dimensional Armory Ring.
The AA takes one hour to refresh. The ring works before you summon a pet.</p>
<ol><li>Right-click the ring in your inventory. Chat lists 22 equipment locations.</li>
<li>Place a compatible item on your cursor. Choose an empty location to store it.</li>
<li>To withdraw an item, empty your cursor and select the occupied location.</li></ol>
<p>The ring uses your existing Magician pet equipment. You can store up to 15 pieces across those locations.
Your next Magician pet uses the stored gear. Losing the ring leaves the equipment in storage.</p>""")
    edit('pets', '<p>The eight Magician Vocarate', '<h2 id="kunark-elementals">Kunark elementals</h2><p>The eight Magician Vocarate')
    edit('combat', 'Clients gain 0.1% per heroic INT on direct damage and per heroic WIS on direct healing before final caps. DoTs and HoTs do not gain the heroic multiplier.', HEROICS)
    edit('equipment', 'Each heroic INT point adds 0.1% direct damage. Each heroic WIS point adds 0.1% direct healing. DoTs and HoTs do not receive this multiplier.', HEROICS)
    extend('equipment', """
<h2 id="classic-bonuses">Classic equipment and the Temple of Solusek Ro</h2>
<p>Visit the Temple of Solusek Ro during Classic for the Lambent and Darkforge quest givers and the Ro cauldron.
See <a href="#class-armor-candidate">class armor rewards</a>.</p>
<p>Check the effects on crafted and quest gear. Nightcap added attack, defense and recovery bonuses across 149 Classic item families.
All four qualities can have these bonuses. A separate change adjusted worn ATK on 135 families from Polished through Ascended.
The base worn ATK cap stays at 250.</p>""")
    extend('combat', """
<h2 id="death-touch">NPC Death Touch</h2>
<p>NPCs no longer cast Death Touch against players. This includes Cazic Touch and Touch of Vinitras.
You can fight Master Yael, the Keeper of Souls and the Spiroc Lord without that instant kill.
Their ordinary attacks, spells and other encounter rules still apply.</p>
<h2 id="finishing-attacks">Finishing attacks and critical hits</h2>
<p>Headshot, Decapitation, Anatomy and Finishing Blow add damage to ordinary enemies at or below your level.
The AA bonus cannot exceed 15% of the enemy’s maximum HP. Your level and the ability’s damage can lower it further.
Finishing Blow also requires low health.</p>
<p>Rare spawns, raid targets, players, bots, owned pets and swarm pets take no extra damage from these abilities.
Your normal qualifying attack still applies.</p>
<p>Combat Fury uses the highest eligible rank from your shared, Rogue and Ranger abilities.
That rank also counts toward Veteran’s Wrath. Duplicate ranks do not add together.</p>
<p>Warlord’s Tenacity scales bonus health, initial healing and later damage with your level.
At level 50, rank six grants 1,000 extra HP and a base heal of 1,136. Its base periodic damage is 136.</p>
<p>Rank one of Rage of Rallos Zek lasts 12 seconds. Rank one of Bloodlust lasts 24 seconds.
Both timers start when the effect begins.</p>""")
    edit('combat', 'The six Monk attacks participate while keeping their skill requirements.',
         'Kick and Frenzy work with an eligible class in any slot. The six Monk attacks keep their skill requirements.')
    extend('features', """
<h2 id="bosses-and-aa">Bosses and class abilities</h2>
<p>NPCs no longer cast <a href="combat.html#death-touch">Death Touch</a> against players.
Check the <a href="combat.html#finishing-attacks">limits on finishing attacks</a> before you fight a boss.</p>
<p>Any class can learn <a href="multiclass.html#awareness">Situational Awareness</a> to find nearby enemies.
Use <a href="item-upgrades.html#consume-item">Consume Item</a> to train gear with spare copies.
Magicians can store pet gear through <a href="pets.html#dimensional-armory">Dimensional Armory</a>.
See <a href="multiclass.html#class-ranks">class abilities</a> for Return Bash and Troubadour’s Weapon Mastery.</p>""", first=True)
    edit('index', 'Compare Nightcap with standard RoF2 by topic.',
         'Compare Nightcap with standard RoF2 by topic. Find <a href="changes.html#experience-and-aa">AA choices</a> and <a href="changes.html#bosses-and-special-attacks">boss changes</a>.')
    extend('recent-changes', """
<h2 id="expanded-changes">December 20, 2026 · Expanded Changes guide</h2>
<p><a href="changes.html">Changes</a> now covers more of the rules already in play.
Read about <a href="combat.html#death-touch">NPC Death Touch</a>, <a href="multiclass.html#awareness">Situational Awareness</a>,
<a href="item-upgrades.html#consume-item">Consume Item</a> and <a href="pets.html#dimensional-armory">Dimensional Armory</a>.
See the <a href="multiclass.html#mastery-access">six Mastery of the Past ranks</a> and <a href="multiclass.html#custom-aa">Volatile Mana Blaze damage</a>.</p>
<p>Open <strong>On this page</strong> above a guide to see its topics. The list scrolls away with the article.</p>""", first=True)
    edit('zone-hunt', 'with60/30/8/2quality weights', 'with 60%, 30%, 8% and 2% chances by quality')
    edit('dungeon-modes', 'During, if the task objectives', 'If the task objectives')
    edit('dungeon-modes', '<h2 id="testing">Play still required</h2>',
         '<p>If an old private instance hides Raid and Grind, ask the Keeper to leave that instance. '
         'Confirm departure and choose a new mode.</p><h2 id="testing">Dungeon equipment</h2>')
    edit('combat', 'Equip Primary first. Drag the second weapon to Secondary.',
         'Equip Primary first. Drag the second weapon to Secondary. Drop a replacement on either hand to swap it. '
         'Picking up Primary moves the other weapon to Primary.')
    navigation(root)
    for slug, page in data.items():
        page['updated'] = DATE
        page['sources'].append('docs/ops/wiki-history.md')
        (directory / (slug + '.json')).write_bytes((json.dumps(page, indent=2, ensure_ascii=False) + '\n').encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wiki', type=Path)
    update(parser.parse_args().wiki)
