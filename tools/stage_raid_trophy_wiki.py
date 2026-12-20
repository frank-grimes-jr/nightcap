"""Prepare a separate candidate from the current complete player wiki source."""
import argparse
from html import escape
import json
from pathlib import Path
import shutil
import sys

from raid_trophies import ROOT, CATALOG, catalog

sys.path.insert(0, str(ROOT / "wiki"))
from trophy_catalog import BOSSES, GUIDES, KUNARK, TRAIN, quality_table


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected one instance of {old}")
    return text.replace(old, new)


def stage(source, output):
    source, output = source.resolve(), output.resolve()
    if output.is_relative_to(source) or output.exists():
        raise ValueError("Use a new directory outside the retained wiki source")
    shutil.copytree(source, output, ignore=shutil.ignore_patterns("dist", "__pycache__", ".git"))
    wiki = output / "wiki"
    classic = json.loads((output / "config/classic-raid-augments.json").read_bytes())
    if classic != json.loads((ROOT / "config/classic-raid-augments.json").read_bytes()):
        raise ValueError("Classic sources changed")
    shutil.copyfile(CATALOG, output / "config" / CATALOG.name)
    shutil.copyfile(ROOT / "wiki/trophy_catalog.py", wiki / "trophy_catalog.py")
    ledger = wiki / "content-review.json"
    review = json.loads(ledger.read_bytes())
    if "wiki/trophy_catalog.py" not in review["source_paths"]:
        review["source_paths"].append("wiki/trophy_catalog.py")
        ledger.write_text(json.dumps(review, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    loader = wiki / "catalog.py"
    loader.write_text(once(loader.read_text(encoding="utf-8"), "from raid_augment_catalog import add_raid_rewards",
                           "from trophy_catalog import add_raid_rewards"), encoding="utf-8")
    items = catalog()

    def update(slug, transform):
        path = wiki / "articles" / (slug + ".json")
        article = json.loads(path.read_bytes())
        article["body"] = transform(article["body"])
        article["updated"] = "2026-12-20"
        article["sources"].append("config/raid-trophy-tiers.json")
        path.write_text(json.dumps(article, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    def classic_guide(body):
        # Preserve the boss and drop rates, along with the existing planar effect text.
        start, end = body.index("<table>"), body.index("</table>") + len("</table>")
        parts = [body[:start], f"<p>Each boss drops the Original quality. {TRAIN}.</p>"]
        for item, original in zip(items[:16], classic, strict=True):
            assert original["id"] == item["id"]
            source = ", ".join(BOSSES[n] for _, n, _ in original["sources"])
            chance = original["sources"][0][2]
            parts.append(f'<h3>{escape(item["name"])}</h3><p>{source} · {chance}%</p>')
            if item["id"] >= 963213:
                row = body.split(f'item-{item["id"]}.html">')[1].split("</tr>")[0]
                parts.append(f'<p>{row.split("<td>")[-1].split("</td>")[0]}</p>')
            parts.append(quality_table(item))
        return "".join(parts) + body[end:]

    def kunark_guide(body):
        start = body.index('<div class="k-grid">', body.index('<h2 id="trophies">'))
        end = body.index('<h2 id="combat">', start)
        parts = [body[:start], f'<p>Each boss drops the Original quality. {TRAIN}.</p>']
        for item, boss in zip(items[16:], KUNARK, strict=True):
            assert escape(item["name"]) in body[start:end]
            level = 55 if item["id"] < 963223 else 60
            parts.append(f'<h3>{escape(item["name"])}</h3><p>{boss} · level {level}</p>{quality_table(item)}')
        return "".join(parts) + body[end:]

    update("classic-raid-augments", classic_guide)
    update("kunark-raids", kunark_guide)
    instructions = (
        '<h2 id="trophies">Train a chest trophy</h2>'
        f'<p>{GUIDES} start at Original quality. Each quality is a separate LORE item. You can wear one trophy.</p>'
        '<ol><li>Use safe removal to take the trophy out of your chest armor. No distiller is necessary.</li>'
        '<li>Put the loose trophy in Power Source. Meet its required level first.</li>'
        '<li>Earn combat XP. Use <code>#itemxp</code> to check your progress.</li>'
        '<li>Train through Polished and Exalted to Ascended.</li>'
        '<li>Put the trophy in a Type 22 socket on chest armor.</li></ol>'
        '<p>Finish a quality before you insert the trophy. The socket saves the quality but can lose partial progress.</p>'
        '<p>The trophy gives no bonuses during training. If you already have the next quality, the LORE rule can stop the upgrade.</p>'
        '<p>You can use <a href="#attunement">Item Attunement</a>. One click spends all unspent AA points.</p>'
        '<p>Consume Item, the Reforging Box and <code>#zoneforge</code> do not upgrade trophies.</p>')
    update("item-upgrades", lambda s: once(s, '<h2 id="attunement">', instructions + '<h2 id="attunement">'))
    update("features", lambda s: once(s, '<h3 id="power-source-training">Power Source training</h3>',
                                     f'<h3 id="power-source-training">Power Source training</h3><p>{TRAIN} through four qualities.</p>'))
    update("changes", lambda s: once(s, "Kunark has separate trophies.",
                                    f"Kunark has separate trophies. {TRAIN} from Original to Ascended."))
    update("index", lambda s: once(s, 'Kunark dragon loot</a>.</p>', f'Kunark dragon loot</a>. {TRAIN}.</p>'))
    update("commands", lambda s: once(s, "progress of the item in the Power Source slot.",
                                     f"progress of the item in the Power Source slot. {TRAIN}."))
    for name in ("equipment", "augment-audit"):
        update(name, lambda s: once(s, "chest trophy for damage, healing, defense or resource recovery.",
                                    f"chest trophy for damage, healing, defense or resource recovery. {TRAIN}."))
    update("kunark-equipment", lambda s: once(s, "Chest trophies still require the chest slot.",
                                              f"Use a chest socket for trophy bonuses. {TRAIN}."))
    update("kunark", lambda s: once(s, "Its six dragon trophies require 60.",
                                    f"Its six dragon trophies require 60. {TRAIN}."))
    update("loot-finder", lambda s: once(s, "The separate Heartscale roll has a 20% chance.",
                                        "The separate roll for the Original Heartscale has a 20% chance."))
    update("recent-changes", lambda s: '<h2 id="trophy-qualities">Chest trophy qualities</h2>'
           f'<p>Compare all four qualities of {GUIDES}. {TRAIN} from Original to Ascended.</p>' + s)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    stage(args.source, args.output)
