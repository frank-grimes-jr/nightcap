"""Stage the Grind guide on a private copy of the reviewed Hole and Defender guide."""
import argparse
import json
from pathlib import Path

PUBLIC = ("Use Alter Plane: Hate to reach the public Plane of Hate. Find the thought destroyer at "
          "<code>-615, -214, 3</code>. Take the Tainted Darksteel Breastplate. "
          "The private Raid and Grind runs do not have this enemy.")
CAMP = ("Find Thought Destroyer in a Plane of Hate Grind run at <code>-645, -300, 3</code>. "
        "Look southeast of the ashenbone drake near the Maestro. "
        "He drops one Tainted Darksteel Breastplate for Fiery Defender. "
        "He is optional and does not count toward the four bosses. "
        "Raid runs exclude him.")
TIMER = ("His respawn time is 11 hours 24 minutes to 12 hours 36 minutes. "
         "A new run with the same owner keeps the remaining time.")
LINK = '<a href="kunark-pal.html#defender">Fiery Defender</a>'
NOTE = '<p>Plane of Hate Grind runs include Thought Destroyer for ' + LINK + '.</p>'


def stage(wiki):
    pending = {}
    for slug in ("kunark-pal", "dungeon-modes", "travel", "kunark-epics", "features", "index", "recent-changes"):
        path = wiki / "articles" / (slug + ".json")
        page = json.loads(path.read_bytes())
        body = page["body"]
        if "Thought Destroyer" in body:
            raise ValueError("Review the existing Thought Destroyer guide on " + slug)
        if slug == "kunark-pal":
            body = body.replace(PUBLIC, CAMP + " " + TIMER +
                                " You can also use Alter Plane: Hate to reach the public zone. "
                                "The public spawn is at <code>-615, -214, 3</code>.")
        elif slug == "dungeon-modes":
            count = "The density update adds 47 ordinary enemies to reduce empty stretches, bringing managed Hate to 222 encounter points plus its Keeper."
            if body.count(count) != 1:
                raise ValueError("Review the Plane of Hate population")
            body = body.replace(count, "Raid has 222 encounter points and the Keeper. Grind has 223 encounter points and the Keeper.")
            title = "<h3>Plane of Hate</h3>"
            body = body.replace(title, title + "<p>" + CAMP + " " + TIMER + "</p>", 1)
        elif slug == "travel":
            title = '<h2 id="hate-layout">Plane of Hate runs</h2>'
            body = body.replace(title, title + NOTE, 1)
        elif slug == "recent-changes":
            body = '<h2 id="hate-grind">December 18, 2026 - Plane of Hate</h2>' + NOTE + body
        else:
            body = body.replace("</p>", "</p>" + NOTE, 1)
        if body == page["body"] or body.count("Thought Destroyer") != 1:
            raise ValueError("Check the predecessor for " + slug)
        page["body"] = body
        page["updated"] = "2026-12-18"
        page["sources"].append("docs/dungeons/hate-grind/README.md")
        pending[path] = json.dumps(page, ensure_ascii=False, indent=2) + "\n"
    for path, content in pending.items():
        path.write_bytes(content.encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wiki", type=Path)
    stage(parser.parse_args().wiki)
