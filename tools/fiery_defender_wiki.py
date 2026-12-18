"""Stage the Fiery Defender guide in a private copy of the current player wiki."""
import argparse
import json
from pathlib import Path

LINK = '<a href="kunark-pal.html#defender">Fiery Defender</a>'
OLD = "The Fiery Defender route also works in Classic."
NEW = "You can start with Paladin in any class slot. The Keeper appears when the server has Kunark."
ROUTE = """<h2 id="defender">Fiery Defender</h2>
<p>Bring Fiery Avenger for the last trade. The locations below use the same order as <code>/loc</code>.</p>
<ol>
<li>Find Kirak Vil in Nektulos Forest at <code>2046, -791, 41</code>. Say <code>I am a paladin</code>. Defeat him for the Tainted Darksteel Shield.</li>
<li>Go to the west graveyard at the base of the undead tower in <a href="travel.html#hole-entrance">The Hole</a>. Find the Keeper of the Tombs at <code>803, 567, -670</code>. Defeat him for the Tainted Darksteel Sword.</li>
<li>Use Alter Plane: Hate to reach the public Plane of Hate. Find the thought destroyer at <code>-615, -214, 3</code>. Take the Tainted Darksteel Breastplate. The private Raid and Grind runs do not have this enemy.</li>
<li>In North Kaladim, tell Jark <code>I will get your dinner</code>. Ask Nella Stonebraids about <code>dinner</code>. Give his meal to Jark for a Pure Crystal.</li>
<li>Give the shield to Elia the Pure in Northern Felwithe for the Gleaming Crested Shield.</li>
<li>Find the peasant woman in West Freeport at <code>-193, -730, -28</code>. Say <code>I will take it to him</code>. Take her bucket to Joshua at <code>-246, -706, -25</code> for a Bucket of Pure Water.</li>
<li>In Erudin, give Reklon Gnallen the sword with the pure water. Then give him the breastplate with the Pure Crystal. Give him all three Gleaming Crested items for the Mark of Atonement.</li>
<li>Give the mark and Fiery Avenger together to Irak Altil in the Plane of Fear.</li>
</ol>"""


def stage(root):
    changes = {}
    for slug in ("kunark-pal", "kunark-epics", "features", "index", "recent-changes", "travel"):
        path = root / "articles" / f"{slug}.json"
        article = json.loads(path.read_bytes())
        body = article["body"]
        if 'id="defender"' in body or "kunark-pal.html#defender" in body:
            raise ValueError("Review existing guide " + slug)
        if slug.startswith("kunark-"):
            if body.count(OLD) != 1:
                raise ValueError("Review predecessor " + slug)
            body = body.replace(OLD, NEW)
        if slug == "kunark-pal":
            anchor = '<h2 id="level-52">'
            body = body.replace(anchor, ROUTE + anchor, 1)
        elif slug == "kunark-epics":
            body = body.replace(NEW, NEW + " Follow the " + LINK + " guide.", 1)
        elif slug == "recent-changes":
            body = ('<h2 id="defender">Fiery Defender</h2><p>Kirak Vil answers the Paladin challenge. '
                    'The Keeper of the Tombs is in the west graveyard. '
                    'Use any Paladin slot for the water quest. See ' + LINK + '.</p>' + body)
        elif slug == "index":
            anchor = '<a href="kunark-epics.html">Epic quests</a>'
            body = body.replace(anchor, anchor + ' · ' + LINK, 1)
        elif slug == "features":
            body = body.replace('<h2 id="custom-adventures">', '<p>Paladins in any class slot can complete '
                                + LINK + '.</p><h2 id="custom-adventures">', 1)
        else:
            anchor = '<h2 id="missing-zone-files">'
            body = body.replace(anchor, '<p>For ' + LINK + ', go to the west graveyard at '
                                '<code>803, 567, -670</code>.</p>' + anchor, 1)
        if 'id="defender"' not in body and LINK not in body:
            raise ValueError("Missing insertion point " + slug)
        article["body"] = body
        article["updated"] = "2026-12-18"
        article["sources"].append("docs/quests/fiery-defender/README.md")
        changes[path] = json.dumps(article, ensure_ascii=False, indent=2) + "\n"
    for path, text in changes.items():
        path.write_bytes(text.encode("utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("private_wiki", type=Path)
    stage(parser.parse_args().private_wiki)
