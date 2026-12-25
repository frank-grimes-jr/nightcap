"""Cultural armor walkthroughs. Build offline from a small public recipe selection."""
from html import escape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT/'cultural-examples.json'
TRADES = {'Smithing': (4375, 27826, 5415), 'Tailoring': (3475, 2778, 3311)}
GRADES = ('Basic', 'Imbued', 'Mastercrafted')
CLASSES = ('Warrior','Cleric','Paladin','Ranger','Shadow Knight','Druid','Monk','Bard',
           'Rogue','Shaman','Necromancer','Wizard','Magician','Enchanter','Beastlord','Berserker')
TIPS = {
    4375: 'Buy Leather Padding from Haldra in the East Commonlands tunnel. Brew the Sea Temper first.',
    27826: 'Use an Imbued Diamond for Mithaniel Marr. A different gem can make a girdle with the same name for another deity.',
    5415: 'Make the rings with Sarnak Blood in the Kunark recipe. Use Royal Temper for the final combine.',
    3475: 'Use two Studs and a regular Brute Hide. This version has no deity restriction.',
    2778: 'The Imbued Plains Pebble selects Karana. Use a regular Brute Hide for this belt.',
    3311: 'Use High Quality Brute Hide for this version. You must have Druid as one of your classes to wear it.',
}


def examples(index):
    """Select player-visible fields and check the output identity and quantity."""
    items = {x['id']:x for x in index['item']}
    recipes = {r['id']:r for r in index['recipe']}
    approved = {x['recipe_id']:x['ascended_item_id'] for x in
                json.loads((ROOT.parent/'docs/items/cultural-armor-catalog.json').read_bytes())}
    armor = {i for i,x in items.items() if x.get('grade')}
    if armor != set(approved.values()) or any(items[i].get('reqlevel') for i in armor):
        raise ValueError('Review the cultural armor count and minimum character levels')
    rows = []
    for skill, ids in TRADES.items():
        for grade, key in zip(GRADES, ids):
            r = recipes[key]
            x = items[approved[key]]
            if (r['outputs'] != [[x['id'], 1]] or r['skill'] != skill or x['grade'] != grade
                    or r['learn'] or r['required'] or x.get('reqlevel') or x['slots'] != 1 << 20):
                raise ValueError(f'Review cultural example {key}')
            rows.append(dict(recipe=key, item=x['id'], name=x['name'].removesuffix(' (Ascended)'),
                             grade=grade, skill=skill, trivial=r['trivial'], stations=r['stations'],
                             classes=[c for i,c in enumerate(CLASSES) if x['classes'] & (1 << i)],
                             faith=x['faith'], ac=x['ac'], hp=x['hp'], mana=x.get('mana',0),
                             inputs=[[i,items[i]['name'],n] for i,n in r['inputs']]))
    return rows


def recipe(row):
    key = row['recipe']
    ingredients = []
    for item,name,count in row['inputs']:
        note = ' <small>returned</small>' if item in (10489,9724) else ''
        ingredients.append(f'<li><b>{count} ×</b> <a href="search.html?kind=item&amp;id={item}">{escape(name)}</a>{note}</li>')
    if row['skill']=='Smithing':
        station = 'Freeport Forge in West Freeport or Royal Qeynos Forge in South Qeynos'
    else:
        station = ' or '.join(map(escape,row['stations']))
    faith = 'Any deity' if row['faith']=='Unrestricted' else 'Deity · '+escape(row['faith'])
    return f"""<section class="waist-recipe" id="recipe-{key}" data-recipe="{key}">
<h3>{escape(row['name'])} <span>#{key}</span></h3>
<p class="small-stats">{row['ac']} AC · {row['hp']} HP · {row['mana']} mana</p>
<p><strong>Wear</strong> · {escape(', '.join(row['classes']))} · {faith}</p>
<p><strong>Use</strong> · {station}</p>
<ul class="parts">{''.join(ingredients)}</ul>
<p>{TIPS[key]}</p>
<p class="yield"><strong>Result</strong> · 1 × <a href="search.html?kind=item&amp;id={row['item']}">{escape(row['name'])} (Ascended)</a></p>
<a class="full-route" href="search.html?kind=recipe&amp;id={key}">Full crafting tree and sources</a>
</section>"""


def walkthrough():
    rows = json.loads(EXAMPLES.read_bytes())
    controls = ''.join(f'<button type="button" data-trade="{t}">{t}</button>' for t in TRADES)
    parts = [f"""<section class="walkthrough">
<h2 id="cultural-armor">Make your first piece</h2>
<p>Craft any grade directly. Each recipe makes a new belt, so you can skip the earlier grades.</p>
<div class="trade-switch" role="group" aria-label="Choose a tradeskill" hidden>{controls}</div>"""]
    for skill in TRADES:
        group = [r for r in rows if r['skill']==skill]
        parts.append(f'<div class="trade-example" data-examples="{skill}"><div class="grade-list"><h3>{skill} recipes</h3>')
        for r in group:
            label = escape(r['name'])
            parts.append(f"""<a class="grade-choice" href="#recipe-{r['recipe']}">
<span><strong>{r['grade']}</strong><span class="grade-piece"> · {label}</span></span>
<span class="grade-stats">{r['ac']} AC · {r['hp']} HP · {r['mana']} mana</span>
<span>Trivial {r['trivial']}</span></a>""")
        parts.append(f"""<p class="skill-note"><strong>Trivial</strong> is the {skill} skill at which you stop gaining skill from this recipe.
You can try the combine earlier.</p></div>
<div class="example-steps">{''.join(map(recipe,group))}</div></div>""")
    parts.append("""<p class="combine-step"><strong>To craft</strong> · Open the forge or kit. Add the quantities shown and select <strong>Combine</strong>.
A failed combine can cost materials.</p>
<details class="station-help"><summary>Forge locations and the Sea Temper recipe</summary>
<p>Use the Freeport Forge in West Freeport at <code>/loc -355, 42, -10</code>.
The Royal Qeynos Forge is in South Qeynos at <code>/loc 374, -369, 0</code>.</p>
<p>In a brew barrel, combine 1 Fish Wine, 1 Saltwater Seaweed and 2 Mugs of Sea Foam.
At Fishing 50, fish for the seaweed in the Ocean of Tears or Timorous Deep.
Cyclopes in the Ocean of Tears can drop Mugs of Sea Foam.</p>
<p>The Smithy Hammer returns on success or failure for the Mithaniel Marr Imbued Field Plate Girdle.</p></details></section>""")
    return ''.join(parts)


def guide(sets):
    """Retain the owning tradeskill reference and all published fragments."""
    blocks = re.split(r'<h3 id="([^"]+)">[^<]+</h3>',sets)
    intro = blocks[0].split('</h2>',1)[1]
    notes = dict(zip(blocks[1::2],blocks[2::2]))
    # Keep the numeric set table and proc rules in the same source as Tradeskills.
    bonuses = intro[intro.index('<p>Wear two,'):]
    return """<div class="cultural-guide">
<nav class="guide-links" aria-label="Cultural armor topics"><a href="#cultural-armor">Example recipes</a>
<a href="#recipe-book">Find your armor</a><a href="#cultural-sets">Levels and set bonuses</a>
<a href="#kunark-smithing">Kunark supplies</a><a href="#kunark-cultural">Level 60 bonus</a></nav>
<p><strong>What level do I need?</strong> You can wear all three grades from level 1 if your class and deity match. Set bonuses grow as you level.</p>
<p><strong>Which grade?</strong> Start with Basic for dungeons. Try Imbued for a deity set. Compare Mastercrafted pieces with raid drops.</p>""" + walkthrough() + """
<h2 id="recipe-book">Find a recipe for your character</h2>
<p>Any one of your classes can qualify. Check your deity, the god you chose at character creation.
Two items can share a name and require different gems.</p>
<div id="armor-finder"><p><a href="search.html?kind=item&amp;grade=All">Browse all 944 pieces</a> ·
<a href="search.html?kind=item&amp;id=623887">Luminant Heraldic Breastplate</a> ·
<a href="search.html?kind=recipe&amp;q=Sarnak+Blood+Kunark">Kunark supply recipes</a></p></div>
<h2 id="cultural-sets">What changes as you level?</h2>
<dl class="level-notes">
<dt>When you craft</dt><dd>All three grades give Ascended quality on success.
You need no Reforging Box. Existing Normal pieces keep their quality.</dd>
<dt>Before level 45</dt><dd>Wear matching pieces to unlock set bonuses at 2, 4, 6 and 8 positions.
The passive bonuses scale with your level.</dd>
<dt>Level 45</dt><dd>Passive bonuses reach full strength. Two eligible Mithaniel Marr pieces give an extra 50 HP and 50 mana.</dd>
<dt>Level 60 in Kunark</dt><dd>A matching Dragonstone and a Veeshan’s Peak chest trophy can improve Mastercrafted gear.</dd>
</dl>
<details class="guide-topic" id="deity-bonuses"><summary>Compare the 15 deity sets and the Valor effect</summary>""" + bonuses + """</details>
<details class="guide-topic" id="kunark-smithing"><summary>Make Kunark supplies with Sarnak Blood</summary>""" + notes['kunark-smithing'] + """</details>
<details class="guide-topic" id="kunark-stats"><summary>Compare dungeon and raid drops with crafted gear</summary>""" + notes['kunark-stats'] + """</details>
<details class="guide-topic" id="kunark-cultural"><summary>Activate the level 60 Veeshan’s Peak bonus</summary>""" + notes['kunark-cultural'] + """</details>
</div>"""


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Check the six examples against a public library index.')
    parser.add_argument('index', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    data = examples(json.loads(args.index.read_bytes()))
    if args.write:
        EXAMPLES.write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n', encoding='utf-8', newline='\n')
    elif json.loads(EXAMPLES.read_bytes()) != data:
        raise SystemExit('Recipe values changed. Review the guide before replacing examples.')
    print('Matched six finished recipes across both tradeskills.')
