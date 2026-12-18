"""Stage the Recall guide changes on a private copy of the public Restora source."""
import hashlib
import json
from pathlib import Path
import shutil
import sys


def stage(source, dest):
    dist = source / "wiki/dist"
    manifest = json.loads((source.parent / "20261217-restora-v1.tar.json").read_bytes())
    actual = {p.relative_to(dist).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in dist.rglob("*") if p.is_file()}
    if actual != manifest or len(actual) != 661:
        raise ValueError("Review the current public predecessor before staging")
    shutil.copytree(source, dest, ignore=shutil.ignore_patterns("dist", "__pycache__", ".git"))

    def edit(slug, change):
        path = dest / "wiki/articles" / (slug + ".json")
        article = json.loads(path.read_bytes())
        body = article["body"]
        if 'id="recall-update"' in body:
            raise ValueError("Recall update already staged")
        for before, after in change:
            if before and body.count(before) != 1:
                raise ValueError(f"Review changed {slug} text")
            body = body.replace(before, after, 1)
        article["body"] = body
        article["updated"] = "2026-12-17"
        article["sources"].append("docs/ops/recall/README.md")
        path.write_bytes((json.dumps(article, ensure_ascii=False, indent=2) + "\n").encode())

    link = '<a href="travel.html#recall">Nightcap Recall</a>'
    travel = json.loads((source / "wiki/articles/travel.json").read_bytes())["body"]
    first = travel.index('<h2 id="recall">')
    end = travel.index('<h2 id="waypoint-travel">', first)
    note = travel.index('<p class="notice"><strong>Recall labels corrected')
    edit("travel", [
        (travel[first:end],
         '<h2 id="recall">Nightcap Recall</h2>'
         '<p>Each character gets Nightcap Recall for free at level 1. It returns you to the East Commonlands tunnel. '
         'It takes five seconds to cast. You can use it again after ten minutes. Your bind point stays the same.</p>'
         '<ol><li>Press <strong>V</strong> and open <strong>General</strong>.</li>'
         '<li>Clear <strong>Can Purchase</strong> and <strong>Recommended AA</strong> to see abilities you already have.</li>'
         '<li>Select <strong>Nightcap Recall</strong> and click <strong>Hotkey</strong>.</li>'
         '<li>Put the button in an empty slot on your hotbar.</li></ol>'
         '<p>The ability stays with you when you reset your AAs. If an old button shows Unknown, exit EverQuest and select Play in the launcher. '
         'The launcher fixes the label in the same slot. See <a href="combat.html#ability-cooldowns">ability cooldowns</a>.</p>\n'),
        (travel[note:travel.index("</p>", note)+4], ""),
    ])
    edit("commands", [("Ancient Attunement", "Nightcap Recall"), ("Make Hotkey", "Hotkey")])
    edit("combat", [("Ancient Attunement", "Nightcap Recall")])
    edit("getting-started", [('<li>Speak to Merrin', f'<li>Put {link} on your hotbar to return to the tunnel.</li><li>Speak to Merrin')])
    edit("features", [("merchants and travel services.", f"merchants and travel services. Use {link} to return for free.")])
    edit("index", [("Find trainers, merchants and services.", f"Find trainers, merchants and services. Return with {link}.")])
    edit("recent-changes", [("", '<h2 id="recall-update">December 17, 2026 · Nightcap Recall</h2>'
                             f'<p>Look for {link} in General. The AA list and the hotkey now use the same name. '
                             'You choose where to put the button.</p>')])


if __name__ == "__main__":
    stage(*map(Path, sys.argv[1:]))
