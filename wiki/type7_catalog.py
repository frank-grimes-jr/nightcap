"""Generate player pages from the same gem definitions as the database migration."""
from html import escape
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import type7_drops as drops

SOURCE = "config/type7-drops.json"
LINK = '<a href="type-7-augments.html">Type 7 gems</a>'
FIT = {
    "Accessory": "Charm, ears, face, neck, shoulders, back, fingers and waist",
    "Armor": "Head, arms, wrists, hands, chest, legs and feet",
    "Held": "Range, primary and secondary, including shields",
}
RANGES = ["1 to 14", "15 to 29", "30 to 44", "45 and higher in Classic or 45 to 54 in Kunark",
          "55 and higher in Kunark", "60 and higher in the original Veeshan’s Peak"]
PEAK = ('In <a href="kunark-raids.html#dragonstones">Veeshan’s Peak</a>, one in four Deepfire Opal drops becomes a matching Prismatic Dragonstone. '
        'Hunt racnars, guardian wurms, lava drakes and the six dragons. '
        'The chance per kill is 0.5% for regular enemies and 1.5% for the ancient racnar and each raid dragon. '
        'A chest trophy can drop on the same kill.')
CHANCE = ("An eligible enemy has a 2% chance to drop one gem. "
          "The chance is 6% for enemies with a rare or raid flag.")


def article(slug, title, summary, body):
    return dict(slug=slug, title=title, category="Equipment", summary=summary, body=body,
                status="Live testing", updated="2026-12-20", sources=[SOURCE])


def guide(data, rows):
    body = [
        '<h2 id="drops">Find a gem</h2>',
        f'<p>{CHANCE} A named enemy can have the usual 2% chance.</p>',
        '<p>Hunt regular enemies in the areas below. The enemy level determines the gem. '
        'Pets, merchants, summoned enemies and campaign memories give no gems.</p>',
        '<p>Gems can drop at Original, Polished, Exalted or Ascended quality. '
        'The chance for each design applies when a gem drops.</p>',
        '<h2 id="fit">Choose a socket</h2>',
        '<p>Inspect your gear for an empty Type 7 socket. Match the equipment position to the gem. '
        'A shield needs a Type 7 socket too.</p>',
        '<ul><li>Accessories (48%) — ' + FIT["Accessory"] + '.</li>'
        '<li>Armor (32%) — ' + FIT["Armor"] + '.</li>'
        '<li>Held items (20%) — ' + FIT["Held"] + '.</li></ul>',
        '<p>Meet the level requirements of the gem and its host. '
        'Use a separate Type 22 socket for a chest trophy.</p>',
        '<h2 id="upgrade">Upgrade a loose gem</h2>',
        '<p>Use safe removal first. You do not need a distiller. '
        'Finish each quality before insertion because a socket can lose partial XP.</p>',
        '<p>Put the loose gem in Power Source and earn combat XP. '
        'Use <code>#itemxp</code> to see your progress. The gem gives no bonuses there.</p>',
        '<p>Alternatively, use the <a href="item-upgrades.html#recipes">Reforging Box</a>. '
        'Combine three identical Originals, four identical Polished gems or four identical Exalted gems for the next quality.</p>',
        '<h2 id="levels">Gem levels</h2><ul>',
    ]
    for band, gem in enumerate(data["bands"]):
        body.append(f'<li><a href="#level-{gem["level"]}">{gem["gem"]}</a> — enemy level {RANGES[band]}.</li>')
    body.append('</ul>')
    for band, gem in enumerate(data["bands"]):
        source = PEAK if band == 5 else (f'Enemy level {RANGES[band]}.' + (' ' + PEAK if band == 4 else ''))
        body.append(f'<h3 id="level-{gem["level"]}">{gem["gem"]} (level {gem["level"]})</h3>'
                    f'<p>{source} Select a design for all four qualities.</p>'
                    '<div class="table-scroll"><table><thead><tr><th>Design</th><th>Fit</th><th>Chance</th>'
                    '<th>Original</th><th>Ascended</th></tr></thead><tbody>')
        for pos, profile in enumerate(data["profiles"]):
            i = 32 * band + pos * 4
            body.append(f'<tr><td><a href="item-{rows[i]["id"]}.html">{profile["name"]}</a></td>'
                        f'<td>{profile["group"]}</td><td>{profile["weight"]}%</td>'
                        f'<td>{drops.stats(rows[i])}</td><td>{drops.stats(rows[i+3])}</td></tr>')
        body.append('</tbody></table></div>')
    for era, name in enumerate(("Classic", "Kunark")):
        body.append(f'<h2 id="{name.lower()}">{name} hunting areas</h2><ul>')
        for z in sorted(data["zones"], key=lambda z: z["name"]):
            if z["expansion"] == era:
                body.append(f'<li>{escape(z["name"])} (<code>{z["short"]}</code>)</li>')
        body.append('</ul>')
    return article("type-7-augments", "Type 7 gems", "Find gems by enemy level, equipment position and quality.",
                   "".join(body))


def add_type7_rewards(articles):
    data = drops.catalog()
    rows = list(drops.items(data))
    pages = {a["slug"]: a for a in articles}
    articles.append(guide(data, rows))
    for start in range(0, len(rows), 4):
        group = rows[start:start + 4]
        band, profile = start // 32, data["profiles"][start // 4 % 8]
        table = '<table><thead><tr><th>Quality</th><th>Bonuses</th></tr></thead><tbody>'
        for quality, row in zip(drops.TIERS, group, strict=True):
            table += (f'<tr><td><a href="item-{row["id"]}.html">{quality}</a></td>'
                      f'<td>{drops.stats(row)}</td></tr>')
        table += '</tbody></table>'
        for quality, row in zip(drops.TIERS, group, strict=True):
            level = row["reqlevel"]
            slug = f'item-{row["id"]}'
            if slug in pages:
                raise ValueError("Occupied wiki item " + slug)
            source = PEAK if band == 5 else (f'Enemy level {RANGES[band]}. {CHANCE}' + (' ' + PEAK if band == 4 else ''))
            body = (f'<p>Level {level} · {quality} · Type 7 socket</p><p>{drops.stats(row)}.</p>'
                    f'<p>{FIT[profile["group"]]}.</p><p>{source}</p>'
                    f'<p>This design accounts for {profile["weight"]}% of the gems at this level.</p>{table}'
                    f'<p>See {LINK} for hunting areas, socket restrictions and upgrades.</p>')
            entry = article(slug, row["Name"], f'Level {level} Type 7 gem. {drops.stats(row)}.', body)
            entry['reward'] = dict(tier=quality, bonus=drops.stats(row), socket=7, family=group[0]['id'],
                                   fit=FIT[profile["group"]], hunting=RANGES[band])
            articles.append(entry)
    for z in data["zones"]:
        page = pages.get("zone-" + z["short"])
        if page:
            page["body"] += f'<h2 id="type-7-gems">Type 7 gems</h2><p>Hunt here for {LINK}. {CHANCE}</p>'
            page["sources"] = [*page.get("sources", []), SOURCE]
            page["updated"] = "2026-12-20"
    pages["items"]["body"] += f'<h2 id="type-7-gems">Type 7 gems</h2><p>Compare all 48 designs of {LINK}.</p>'
    return articles
