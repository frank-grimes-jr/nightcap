"""Stage the Type 7 guide on top of the complete, paired trophy wiki source."""
import argparse
import json
from pathlib import Path
import shutil
import sys

from type7_drops import ROOT

sys.path.insert(0, str(ROOT / "wiki"))
from type7_catalog import LINK, SOURCE


def stage(source, output):
    source, output = source.resolve(), output.resolve()
    if output.exists() or output.is_relative_to(source):
        raise ValueError("Use a new directory outside the retained wiki source")
    loader = source / "wiki/catalog.py"
    code = loader.read_text(encoding="utf-8")
    hook = "    return add_raid_rewards(articles)"
    if code.count(hook) != 1 or "from trophy_catalog import add_raid_rewards" not in code:
        raise ValueError("Review the current wiki loader and trophy pairing")
    shutil.copytree(source, output, ignore=shutil.ignore_patterns("dist", "__pycache__", ".git", "test.log"))
    for path in (SOURCE, "tools/type7_drops.py", "tools/classic_raid_augments.py", "wiki/type7_catalog.py"):
        shutil.copyfile(ROOT / path, output / path)
    wiki = output / "wiki"
    (wiki / "catalog.py").write_text(code.replace(hook, "    from type7_catalog import add_type7_rewards\n"
                                                 "    return add_type7_rewards(add_raid_rewards(articles))"),
                                     encoding="utf-8")
    ledger = wiki / "content-review.json"
    review = json.loads(ledger.read_bytes())
    if "wiki/type7_catalog.py" not in review["source_paths"]:
        review["source_paths"].append("wiki/type7_catalog.py")
        ledger.write_text(json.dumps(review, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Keep the comparison table and its search terms in sync with the source rows.
    from changes.article import article as comparisons
    changes = wiki / "articles/changes.json"
    prior = json.loads(changes.read_bytes())
    rendered = comparisons()
    if "Kunark has separate trophies." not in prior["body"] or "Prismatic Dragonstones" not in rendered["body"]:
        raise ValueError("Review the paired Changes article")
    rendered["sources"] = [s if s != "wiki/articles/type-7-augments.json" else "wiki/type7_catalog.py"
                           for s in rendered["sources"]]
    prior.update(rendered)
    prior["sources"].append(SOURCE)
    changes.write_text(json.dumps(prior, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    stones = '<a href="type-7-augments.html#level-60">Prismatic Dragonstones</a>'
    for slug, text in {
        "kunark-raids": (
            f'The six dragons and the ancient racnar each have a 1.5% chance to drop one of eight {stones}. '
            'Other racnars, guardian wurms and lava drakes have a 0.5% chance. '
            'One in four successful Type 7 rolls gives a Dragonstone in place of a Deepfire Opal. '
            'The separate 20% chest trophy roll stays the same.</p>'
            '<p>Equip these level 60 gems in matching Type 7 sockets. '
            'Use a loose gem to train or combine identical copies in the Reforging Box. '
            'For the level 50 crafted augments, see <a href="tradeskills.html#prismatic">Prismatic scales</a>.'),
        "tradeskills": f'For a level 60 drop that needs no combine, see {stones}. Use the recipes above for level 50 scales.',
        "index": f'Find {LINK} for jewelry, armor, shields and other equipment in Classic and Kunark. Hunt Veeshan’s Peak for {stones}.',
        "features": f'Hunt regular enemies for {LINK} in 50 Classic and 24 Kunark areas. Find {stones} in Veeshan’s Peak.',
        "equipment": f'Choose {LINK} for your equipment position. Check for a Type 7 socket first.',
        "augment-audit": f'See {LINK} for the separate enemy drops. The tables below cover earlier augments.',
        "zone-hunt": f'You can also find {LINK} without a Hunt. These gems use a different socket.',
        "loot-finder": f'Enemies can also drop {LINK}. This separate chance does not appear in the loot tables.',
        "item-upgrades": f'Train loose {LINK} in Power Source or combine identical copies in the Reforging Box.',
        "commands": f'Use <code>#itemxp</code> to check the progress of loose {LINK} in Power Source.',
        "kunark": f'Find {LINK} throughout Kunark. Enemies of level 55 or higher can drop Deepfire Opals.',
        "kunark-equipment": f'Check for Type 7 sockets. Choose {LINK} for accessories, armor, shields and other held items.',
        "recent-changes": f'Find 48 designs of {LINK} in 74 hunting areas. Find level 60 {stones} in Veeshan’s Peak.',
    }.items():
        path = wiki / "articles" / (slug + ".json")
        article = json.loads(path.read_bytes())
        if slug == "kunark-raids":
            anchor = '<h2 id="trophies">'
            assert article["body"].count(anchor) == 1
            article["body"] = article["body"].replace(anchor, f'<h2 id="dragonstones">Prismatic Dragonstones</h2><p>{text}</p>' + anchor)
        elif slug in ("index", "augment-audit", "loot-finder", "kunark-equipment"):
            article["body"] = f'<p>{text}</p>' + article["body"]
        else:
            section = f'<h2 id="type-7-gems">Type 7 gems</h2><p>{text}</p>'
            if slug == "recent-changes":
                section = section.replace('>Type 7 gems</h2>', '>December 20, 2026 · Type 7 gems and Dragonstones</h2>')
            article["body"] = section + article["body"] if slug == "recent-changes" else article["body"] + section
        article["updated"] = "2026-12-20"
        article["sources"].append(SOURCE)
        path.write_text(json.dumps(article, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    stage(args.source, args.output)
