"""Build all four qualities from the same numbers as the raid migration."""
from html import escape
import json
from pathlib import Path

from raid_augment_catalog import BOSSES, EFFECTS, STATS, ZONES

CONFIG = Path(__file__).resolve().parents[1] / "config"
TIERS = ("Original", "Polished", "Exalted", "Ascended")
KUNARK = ["Venril Sathir", "Trakanon", "Talendor", "Silverwing", "Phara Dar",
          "Xygoz", "Druushk", "Nexona", "Hoshkar"]
TRAIN = '<a href="item-upgrades.html#trophies">Train a chest trophy</a>'
GUIDES = ('<a href="classic-raid-augments.html">Classic trophies</a> and '
          '<a href="kunark-raids.html#trophies">Kunark trophies</a>')


def label(key):
    if key.startswith("heroic_"):
        return "Heroic " + key[7:].upper()
    return "endurance" if key == "endur" else STATS[key]


def values(item, tier):
    return " · ".join(f"{v[tier]} {label(k)}" for k, v in item["stats"].items())


def quality_table(item):
    titles = "".join(f'<th scope="col"><a href="item-{item["id"]+32*t}.html">{q}</a></th>'
                     for t, q in enumerate(TIERS))
    rows = "".join(f'<tr><th scope="row">{label(k)}</th>' +
                   "".join(f"<td>{v}</td>" for v in steps) + "</tr>" for k, steps in item["stats"].items())
    return (f'<div class="table-scroll"><table><caption>{escape(item["name"])}</caption>'
            f'<thead><tr><th scope="col">Stat</th>{titles}</tr></thead><tbody>{rows}</tbody></table></div>')


def add_raid_rewards(articles):
    classic = {x["id"]: x for x in json.loads((CONFIG / "classic-raid-augments.json").read_bytes())}
    pages = {a["slug"]: a for a in articles}
    links = {}
    for item in json.loads((CONFIG / "raid-trophy-tiers.json").read_bytes()):
        base = item["id"]
        level = 50 if base in classic else 55 if base < 963223 else 60
        name = escape(item["name"])
        if level == 50:
            sources = classic[base]["sources"]
            zone = ZONES[sources[0][0]]
            title = pages["zone-" + zone]["title"]
            boss = ", ".join(BOSSES[n] for _, n, _ in sources)
            chance = sources[0][2]
            source = f'{boss} in <a href="zone-{zone}.html">{escape(title)}</a>'
            links.setdefault(zone, []).append(f'<li><a href="item-{base}.html">{name}</a> · {boss} · {chance}%</li>')
        else:
            boss = KUNARK[base - 963220]
            chance = 20
            source = f'<a href="kunark-raids.html#trophies">{boss}</a>'
        effect = ""
        if base in EFFECTS:
            effect = f"<p>{EFFECTS[base]}</p><p>All three planar effects share 90 to 91 seconds of reuse.</p>"
        for tier, quality in enumerate(TIERS):
            title = item["name"] + (f" ({quality})" if tier else "")
            body = (f"<p>Level {level} · {quality} · LORE · Type 22 chest socket</p>"
                    f"<p>{values(item, tier)}</p>{effect}"
                    f"<p>{source} · {chance}% chance for the Original trophy per eligible kill.</p>"
                    f"<p>{TRAIN} from Original to Ascended.</p>{quality_table(item)}<p>{GUIDES}.</p>")
            articles.append(dict(slug=f"item-{base+32*tier}", title=title, category="Equipment",
                                 summary=f"Level {level} chest trophy from {boss}.", body=body,
                                 reward=dict(tier=quality, bonus=values(item, tier), socket=22, family=base,
                                             fit="Chest", hunting="Veeshan’s Peak" if level == 60 else boss),
                                 status="Live testing", updated="2026-12-20",
                                 sources=["config/raid-trophy-tiers.json", "config/classic-raid-augments.json"]))
    for zone, items in links.items():
        pages["zone-"+zone]["body"] += ('<h2 id="raid-augments">Raid boss augments</h2>'
                                        f'<p>These bosses drop Original trophies. {TRAIN}.</p><ul>{"".join(items)}</ul>')
    pages["zone-hateplaneb"]["body"] += ('<p>Credited managed Hate raids can earn the '
                                         '<a href="zone-hateplane.html#raid-augments">Hate boss augments</a>.</p>')
    pages["items"]["body"] += f'<h2 id="raid-augments">Raid boss augments</h2><p>Compare {GUIDES}. {TRAIN}.</p>'
    return articles
