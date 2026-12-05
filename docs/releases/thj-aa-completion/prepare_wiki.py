"""Prepare the scoped AA articles against the verified public wiki predecessor."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PUBLIC = Path("E:/EQ_Local_Dev/artifacts/ascended-seven-20261127/wiki-public-candidate")
STAGE = REPO / "artifacts/thj-aa-completion/wiki-package"
PREVIOUS = "20261127-ascended-seven-v1"
RELEASE = "20261205-thj-advancement-v2"
PUBLIC_MANIFEST = "25d30a222e7716f69532e94d8f927e1270f6865ed50b81fbfcb0097b73c7ee38"
FEATURE = "32313f239e7a385b71d6095b8b42b5d07689904a"
BASE = "1884c76948b94e20c3f24e57b54743d50f694449"
SLUGS = ("commands", "equipment", "features", "multiclass", "pets", "recent-changes")


def source(ref, name):
    raw = subprocess.check_output(["git", "show", f"{ref}:wiki/articles/{name}.json"], cwd=REPO)
    return json.loads(raw)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def edit(wiki, name, repository):
    before, candidate = source(BASE, name), source(FEATURE, name)
    assert candidate["body"].endswith(before["body"])
    addition = candidate["body"].removesuffix(before["body"])
    current = wiki / "articles" / f"{name}.json"
    article = json.loads(current.read_bytes())
    if name == "recent-changes":
        anchor = "thj-advancement-candidate" if repository else "additional-advancement"
        section = (
            f'<h2 id="{anchor}">December 5, 2026 · Additional advancement abilities</h2>'
            '<p>Open the AA window to find the new class abilities and expendable glyphs. '
            'Quest rewards, books and scrolls have their own requirements. Ancient Attunement '
            'takes you to the East Commonlands tunnel. '
            '<a href="multiclass.html#thj-advancement">Abilities and requirements</a></p>'
        )
    else:
        marker = "<strong>Test candidate.</strong> "
        assert addition.count(marker) == 1
        section = addition.replace(marker, "")
    if name == "multiclass":
        section += (
            '<p>Veteran abilities use account age. Dragons of Norrath abilities use faction progression. '
            'Group trials in the Muramite Proving Grounds award Trials of Mata Muram. '
            'Each route requires access to its expansion.</p>'
            '<p>After the level cap rises above 50, Enchanters can learn enchantments from scrolls. '
            'Gnomes can earn the three Tinkering Mastery books from Rylin Coil in Ak\'Anon. '
            'Right-click the required scroll or book to learn the rank.</p>'
            '<p>Glyph of Indeterminable Reward costs 25 points per use and gives no combat benefit.</p>'
            '<p>Fully exit EverQuest. Select <strong>Play</strong> in the launcher to get '
            'the current AA descriptions and spells.</p>'
        )
    if repository:
        assert article["body"].startswith(addition), name
        article["body"] = section + article["body"].removeprefix(addition)
        article["sources"].remove(candidate["sources"][-1])
    else:
        assert section not in article["body"] and addition not in article["body"], name
        article["body"] = section + article["body"]
    article["sources"].append("docs/releases/thj-aa-completion/README.md and POOL.md")
    article["updated"] = "2026-12-05"
    write_json(current, article)


def run(cwd, *args):
    subprocess.run(args, cwd=cwd, check=True)


def test_site(wiki):
    # The current public predecessor contains owner-directed Classic QA instructions.
    # Compare every visible/search label in addition to the complete suite result.
    code = """
import json, unittest
from pathlib import Path
from test_public_language import STATUS, Text
suite = unittest.defaultTestLoader.loadTestsFromNames(["test_wiki", "test_refresh", "test_public_language"])
result = unittest.TextTestRunner().run(suite)
labels = {}
dist = Path("dist")
for path in sorted(dist.glob("*.html")):
    words = STATUS.findall(" ".join(Text(path.read_text(encoding="utf-8")).text))
    if words: labels[path.name] = words
for item in json.loads((dist / "search-index.json").read_bytes()):
    words = STATUS.findall(" ".join(item[key] for key in ("title", "summary", "text")))
    if words: labels["search/" + item["slug"]] = words
assert not result.errors and not result.skipped
print(json.dumps(dict(tests=result.testsRun, failures=sorted(case.id() for case, _ in result.failures), labels=labels)))
"""
    output = subprocess.check_output([sys.executable, "-B", "-c", code], cwd=wiki)
    return json.loads(output.splitlines()[-1])


def prepare():
    manifest = PUBLIC / "20261127-ascended-seven-final.tar.json"
    assert hashlib.sha256(manifest.read_bytes()).hexdigest() == PUBLIC_MANIFEST
    old = json.loads(manifest.read_bytes())
    origin_bytes = (json.dumps(old, indent=2) + "\n").encode()
    assert hashlib.sha256(origin_bytes).hexdigest() == "20a767b3addefe2640e31349447e36e68dd4db583a6dfaf1b6a73bb3b6cb8c90"
    for name in ("wiki", "config", "docs"):
        shutil.copytree(PUBLIC / name, STAGE / name, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("dist", "__pycache__"))
    wiki = STAGE / "wiki"
    run(wiki, sys.executable, "-B", "build.py")
    dist = wiki / "dist"
    reproduced = {p.relative_to(dist).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in dist.rglob("*") if p.is_file()}
    assert reproduced == old, "Retained source does not reproduce the public predecessor"
    previous_tests = test_site(wiki)
    expected = ["test_public_language.PublicLanguageTests.test_no_public_development_labels",
                "test_public_language.PublicLanguageTests.test_search_has_no_internal_release_status"]
    assert previous_tests["failures"] == expected and previous_tests["tests"] == 24
    for slug in SLUGS:
        edit(wiki, slug, False)
    package = STAGE / (RELEASE + ".tar.gz")
    candidate_tests = test_site(wiki)
    assert candidate_tests == previous_tests, "The AA update changed test failures or public release labels"
    run(wiki, "node", "test_search.cjs")
    if not package.exists():
        run(wiki, sys.executable, "-B", "build.py", "--package", str(package))
    new = json.loads(package.with_suffix(".json").read_bytes())
    assert new == {p.relative_to(dist).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in dist.rglob("*") if p.is_file()}, "Existing immutable package content differs"
    changed = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))
    assert changed == sorted([n + ".html" for n in SLUGS] + ["search-index.json"]), changed
    return dict(source=FEATURE, public_predecessor=PREVIOUS, files_reproduced=len(old),
                origin_manifest_sha256=hashlib.sha256(origin_bytes).hexdigest(),
                python_tests=candidate_tests["tests"],
                inherited_python_failures=candidate_tests["failures"],
                comparison="Every public development label matches the existing page and search entry.",
                candidate_files=len(new), changed=changed,
                candidate_manifest_sha256=hashlib.sha256(package.with_suffix(".json").read_bytes()).hexdigest(),
                candidate_package_sha256=hashlib.sha256(package.read_bytes()).hexdigest(),
                publication="Prepared only. The main and server promotion covers gameplay.",
                review="Home already links to progression. The AA purchases, grants and summoned ring add no zone drop or catalog value.",
                other_source_drift="October 24 review ledger retains its original revision.",
                player_qa="Open")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--update-repository", action="store_true",
                        help="Update the gameplay repository after production activation is verified.")
    args = parser.parse_args()
    if args.update_repository:
        for slug in SLUGS:
            edit(REPO / "wiki", slug, True)
    else:
        write_json(HERE / "wiki-review.json", prepare())
