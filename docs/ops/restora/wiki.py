"""Stage the Restora guide on a private copy of the verified Kunark v2 wiki."""
import json
from pathlib import Path
import shutil
import sys


def stage(source, dest):
    # Carry the public build dependencies forward. Never touch the predecessor.
    article = source / "wiki/articles"
    original = json.loads((article / "recent-changes.json").read_bytes())
    if 'id="kunark-services"' not in original["body"] or 'id="restora"' in original["body"]:
        raise ValueError("Review the public predecessor before applying this update")
    shutil.copytree(source, dest, ignore=shutil.ignore_patterns("dist", "__pycache__", ".git"))

    def update(slug, before, after):
        path = dest / "wiki/articles" / (slug + ".json")
        data = json.loads(path.read_bytes())
        if before and data["body"].count(before) != 1:
            raise ValueError(f"Review changed text in {slug}")
        data["body"] = data["body"].replace(before, after, 1)
        data["updated"] = "2026-12-17"
        data["sources"].append("server-mods/quests/ecommons/Matron_Restora.pl and docs/ops/restora/README.md")
        path.write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())

    link = '<a href="tunnel.html#blessings">Matron Restora</a>'
    update("tunnel",
           "<p>Hail Matron Restora for movement, health, armor, regeneration, and mana-regeneration buffs suited to your level. Check back every ten levels for the next package.</p>",
           "<p>Hail Matron Restora in the East Commonlands tunnel. Her free buffs improve movement, health, armor, HP regeneration and mana regeneration.</p>"
           "<p>Hail her again at levels 10, 20, 30, 40 and 50. At level 50, Guard adds armor alongside Skin like Nature.</p>"
           '<p>At level 60, complete <a href="personal-progression.html">The Road to Kunark</a> on that character if you have not done so. '
           "Hail Restora again for Natureskin and Armor of Faith. These replace Skin like Nature and Guard.</p>"
           "<p>Both sets include Spirit of Wolf, Chloroplast and Clarity. Use class spells for stronger armor, Regrowth or Clarity II.</p>")
    update("getting-started", "Hail Matron Restora for free buffs.", f"Hail {link} for free buffs.")
    update("features", "Find class trainers, merchants, free buffs and travel services in the tunnel.",
           f"Find class trainers, merchants and travel services. Visit {link} for free buffs through level 60.")
    update("multiclass", "Matron Restora still offers ordinary free buffs.", f"{link} still offers ordinary free buffs.")
    update("personal-progression", "", f"<p>At level 60, hail {link} after you complete The Road to Kunark for your final free buffs.</p>")
    update("recent-changes", "",
           '<h2 id="restora">December 17, 2026 · Free buffs</h2>'
           f'<p>{link} adds Guard at level 50. At level 60, characters who completed The Road to Kunark receive Natureskin and Armor of Faith. '
           "Her health and armor buffs now work together.</p>")


if __name__ == "__main__":
    stage(*map(Path, sys.argv[1:]))
