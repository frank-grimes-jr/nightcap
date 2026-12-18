"""Prepare the player guide and optional maps in private release directories."""
import argparse
import json
from pathlib import Path

import kunark_hole as hole

GUIDE = '<a href="travel.html#public-hole">The Hole</a>'
NOTICE = '<strong>Test feature.</strong> '
ROUTE = """<h3 id="public-hole">The public Hole in Kunark</h3>
<p><strong>Test feature.</strong> The locations below use <code>/loc</code> order. Use the public zone for epic quests and Master Yael. The Instance Keeper still offers the same Raid and Grind objectives.</p>
<ul>
<li>Look for the ratman guard near <code>372, -87, -214</code> for the Dusty Tome. Caradon is at <code>421, -188, -214</code>.</li>
<li>Look for mimics in the bank. Polzin Mrid is at <code>216, -62, -346</code>. Jaeil the Wretched is at <code>238, 873, -469</code>.</li>
<li>At the undead tower, look for the Ghost of Kindle at <code>952, 424, -573</code>. Find High Scale Kirn at <code>903, 525, -570</code>.</li>
<li>In the graveyard, the Ghost of Glohnor can appear in place of a fallen Erudite. For <a href="kunark-pal.html#defender">Fiery Defender</a>, look for the Keeper at <code>803, 567, -670</code>.</li>
<li>At the bottom, look for Nortlav the Scalekeeper at <code>676, 102, -906</code> for a chance at Red Dragon Scales. Master Yael is at <code>733, 210, -893</code>.</li>
</ul>"""


def stage_wiki(wiki):
    edits = {}
    for slug in ("travel", "index", "features", "dungeon-modes", "kunark-epics", "recent-changes"):
        path = wiki / "articles" / (slug + ".json")
        page = json.loads(path.read_bytes())
        old = page["body"]
        if 'id="public-hole"' in old or GUIDE in old:
            raise ValueError("Already staged on " + slug)
        note = '<p>' + NOTICE + 'The public version of ' + GUIDE + ' uses Kunark camps. Raid and Grind objectives stay the same.</p>'
        if slug == "travel":
            if "kunark-pal.html#defender" not in old:
                raise ValueError("Stage the Paladin guide first")
            body = old.replace('<h2 id="missing-zone-files">', ROUTE + '<h2 id="missing-zone-files">', 1)
        elif slug == "dungeon-modes":
            body = old.replace('<h3>The Hole</h3>', '<h3>The Hole</h3>' + note, 1)
        elif slug == "recent-changes":
            body = '<h2 id="public-hole">December 18, 2026 - The Hole</h2>' + note + old
        else:
            body = old.replace('</p>', '</p>' + note, 1)
        if body == old:
            raise ValueError("Review predecessor for " + slug)
        page["body"] = body
        page["updated"] = "2026-12-18"
        page["sources"].append("docs/quests/kunark-hole/README.md")
        edits[path] = json.dumps(page, ensure_ascii=False, indent=2) + "\n"
    for path, text in edits.items():
        path.write_bytes(text.encode())


def stage_maps(source, output):
    # Only replace these known public NPC annotations. Preserve geometry, doors,
    # ground spawns, flavor labels, line endings, colors and all other zone files.
    rows = hole.rows(hole.DOC / "points.tsv")
    labels = {
        "Ghost_Of_Kindle": 15952, "Ghost_Of_Glohnor": 15964, "Dartain_The_Lost": 21904,
        "Caradon": 15892, "Master_Yael": 9310000, "StoneSoul_The_Unmoving": 15787,
        "Kejar_The_Mighty": 21756, "Schnozz_The_Flighty": 21905, "Urwenae_the_Cold": 15932,
        "High_Scale_Kirn": 15965, "Keeper_of_the_Tombs": 16075, "Jaeil_The_Wretched": 15848,
        "Ikurenm_the_Sly": 15836, "Polzin_Mrid": 15901, "Julei_Direaxe": 250540,
        "Rocksoul": 21772,
        "MuckCovered_Elemental": 16021, "Retseth_Tretse(?)": 21828,
        "Tzitzi_the_Crazed_(Roam)": 15730, "Echo_of_Nortlav_(Raid)": 15849,
        "Bejeweled_Elemental": next(i for i, r in rows.items() if "39158:" in r["pool"]),
    }
    rename = {"High_Scale_Kirn": "High_Scale_Kirn_(SHM:1.0)",
              "Keeper_of_the_Tombs": "Keeper_of_the_Tombs_(PAL:1.0)",
              "Echo_of_Nortlav_(Raid)": "Nortlav_the_Scalekeeper", "Retseth_Tretse(?)": "Retseth_Tretse",
              "Tzitzi_the_Crazed_(Roam)": "Tzitzi_the_Crazed"}
    discard = {"HSK_(SHM:1.0)", "KotT_(PAL:1.0)", "the_Ghost_of_Kindle", "Guardian_of_the_Seal", "Protector_of_the_Ruins_(Quest)",
               "Pellillo_Cogswin", "Elemental_Striker"}
    pending = {}
    for theme in ("Nightcap", "Nightcap Dark"):
        path = Path(theme) / "hole_1.txt"
        seen = set()
        out = []
        for line in (source / path).read_bytes().splitlines(keepends=True):
            if not line.startswith(b"P "):
                out.append(line)
                continue
            label = line.split(b", ", 7)[-1].strip().decode("latin1")
            if label in discard or "_(Hunter" in label or (label == "Caradon" and label in seen):
                continue
            if label == "Caradon":
                r = rows[15782]
                suffix = line.split(b",", 3)[3].replace(b"Caradon", b"a_ratman_guard")
                out.append((b"P %.4f, %.4f, %.4f," % (-float(r["loc_x"]), -float(r["loc_y"]),
                                                         float(r["loc_z"]))) + suffix)
            if label in labels:
                if label in seen:
                    raise ValueError("Duplicate map marker " + label)
                seen.add(label)
                r = rows[labels[label]]
                coords = (-float(r["loc_x"]), -float(r["loc_y"]), float(r["loc_z"]))
                suffix = line.split(b",", 3)[3].replace(label.encode(), rename.get(label, label).encode())
                line = (b"P %.4f, %.4f, %.4f," % coords) + suffix
            out.append(line)
        if seen != labels.keys():
            raise ValueError("Review map predecessor " + theme + repr(labels.keys() - seen))
        pending[path] = b"".join(out)
    output.mkdir(parents=True, exist_ok=False)
    for path, data in pending.items():
        (output / path.parent).mkdir()
        (output / path).write_bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wiki", type=Path)
    parser.add_argument("--maps", type=Path, nargs=2, metavar=("SOURCE", "OUTPUT"))
    args = parser.parse_args()
    if args.maps:
        stage_maps(*args.maps)
    if args.wiki:
        stage_wiki(args.wiki)
