"""Stage the Safe Fall guide on a verified private copy of the Restora wiki."""
import hashlib
import json
from pathlib import Path
import shutil
import sys


def stage(source, manifest, dest):
    dist = source / "wiki/dist"
    files = {f.relative_to(dist).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
             for f in dist.rglob("*") if f.is_file()}
    if len(files) != 661 or files != json.loads(manifest.read_bytes()):
        raise ValueError("Check the current public wiki before staging Safe Fall")
    shutil.copytree(source, dest, ignore=shutil.ignore_patterns("dist", "__pycache__", ".git"))

    def insert(slug, anchor, html):
        path = dest / "wiki/articles" / (slug + ".json")
        article = json.loads(path.read_bytes())
        body = article["body"]
        if (anchor and body.count(anchor) != 1) or "safe-fall" in body:
            raise ValueError(f"Review the current {slug} article")
        article["body"] = body.replace(anchor, html + anchor, 1)
        article["updated"] = "2026-12-17"
        article["sources"].append("eq-client-dll/src/trainer_hooks.h and docs/ops/safe-fall/README.md")
        path.write_bytes((json.dumps(article, ensure_ascii=False, indent=2) + "\n").encode())

    link = '<a href="multiclass.html#safe-fall">Safe Fall</a>'
    insert("multiclass", '<h2 id="skill-buttons">',
           '<h2 id="safe-fall">Safe Fall</h2>'
           '<p>Monks learn Safe Fall at level 1, Rogues at level 10 and Bards at level 20. '
           'The class can be in any slot.</p>'
           '<p>Safe Fall works automatically. It reduces fall damage. A long fall can still hurt you.</p>'
           '<p>A fall that would cause damage gives you a chance to improve the skill. '
           'You can gain a skill point even if Safe Fall prevents all the damage.</p>')
    insert("features", '<li id="aa">', f'<li>{link} works with any of your three classes that grants the skill.</li>')
    insert("combat", '<h2 id="npc-target-details">',
           f'<p>{link} can reduce damage when you land. Check the class and level requirements before you jump.</p>')
    insert("recent-changes", "", '<h2 id="safe-fall">December 17, 2026 · Safe Fall</h2>'
           f'<p>{link} now reduces damage and can improve with use when your second or third class grants it. '
           'Exit EverQuest and select Play in the launcher to get the update.</p>')


if __name__ == "__main__":
    stage(*map(Path, sys.argv[1:]))
