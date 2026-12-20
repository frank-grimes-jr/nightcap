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

    for slug, text in {
        "index": f'Find {LINK} for jewelry, armor, shields and other equipment in Classic and Kunark.',
        "features": f'Hunt regular enemies for {LINK} in 50 Classic and 24 Kunark areas. A rare or raid flag increases the chance.',
        "changes": f'Nightcap adds 40 designs of {LINK} to Classic and Kunark. Each design has four qualities.',
        "equipment": f'Choose {LINK} for your equipment position. Check for a Type 7 socket first.',
        "augment-audit": f'See {LINK} for the separate enemy drops. The tables below cover earlier augments.',
        "zone-hunt": f'You can also find {LINK} without a Hunt. These gems use a different socket.',
        "loot-finder": f'Enemies can also drop {LINK}. This separate chance does not appear in the loot tables.',
        "item-upgrades": f'Train loose {LINK} in Power Source or combine identical copies in the Reforging Box.',
        "commands": f'Use <code>#itemxp</code> to check the progress of loose {LINK} in Power Source.',
        "kunark": f'Find {LINK} throughout Kunark. Enemies of level 55 or higher can drop Deepfire Opals.',
        "kunark-equipment": f'Check for Type 7 sockets. Choose {LINK} for accessories, armor, shields and other held items.',
        "recent-changes": f'Find 40 designs of {LINK} in 74 hunting areas. Compare all four qualities and check which equipment fits.',
    }.items():
        path = wiki / "articles" / (slug + ".json")
        article = json.loads(path.read_bytes())
        if slug in ("index", "augment-audit", "loot-finder", "kunark-equipment"):
            article["body"] = f'<p>{text}</p>' + article["body"]
        else:
            section = f'<h2 id="type-7-gems">Type 7 gems</h2><p>{text}</p>'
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
