"""Screen spawn and patrol coordinates with the isolated Master Yael geometry probes."""
import argparse
import csv
import json
import subprocess
from collections import Counter
from pathlib import Path

QA = "nightcap-qa-build-20261127"
BASE = "/tmp/nightcap-master-yael-geometry-20261206-v1/"
DOC = Path(__file__).resolve().parents[1] / "docs/quests/fiery-defender"


def probe(tool, **args):
    return json.loads(subprocess.check_output(
        ["docker", "exec", "-i", QA, BASE + tool], input=json.dumps(args).encode()))


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def check(grids, dest):
    original = json.loads((DOC.parent / "master-yael/native/geometry.json").read_bytes())
    hashes = {}
    for name, key in (("hole.map","map"), ("hole.nav","nav"), ("map/map-probe","map_probe"),
                      ("nav-probe","nav_probe")):
        digest = subprocess.check_output(["docker", "exec", QA, "sha256sum", BASE + name],
                                         text=True).split()[0]
        if digest != original[key + "_sha256"]:
            raise ValueError("Recheck probe or asset " + name)
        hashes[key + "_sha256"] = digest
    homes = rows(dest / "points.tsv")
    routes = {r["grid"] for r in homes if r["grid"] != "0"}
    points = [dict(label="home-"+r["spawn"], x=float(r["loc_x"]), y=float(r["loc_y"]),
                   z=float(r["loc_z"])) for r in homes]
    points += [dict(label=f"grid-{r['grid_id']}-{r['number']}", x=float(r["x"]), y=float(r["y"]),
                    z=float(r["z"])) for r in rows(grids) if r["grid_id"] in routes]
    # The map probe begins eight units above its input. A second ray starting just
    # two units above the NPC distinguishes nearby overhangs from the floor.
    low = [dict(p, z=p["z"]-6) for p in points]
    checks = probe("map/map-probe", map=BASE+"hole.map", points=points+low)["points"]
    stats = Counter()
    with (dest / "terrain-review.tsv").open("w", encoding="utf8", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(["kind_id", "x", "y", "z", "floor_8", "floor_2", "offset", "headroom"])
        for p, upper, lower in zip(points, checks[:len(points)], checks[len(points):], strict=True):
            samples = [r["samples"][0] for r in (upper, lower)]
            floors = [s.get("ground_z") for s in samples]
            options = [s for s in samples if s["ground_hit"]]
            best = min(options, key=lambda s: abs(p["z"]-s["ground_z"])) if options else None
            kind = p["label"].split("-")[0]
            stats[kind] += 1
            delta = round(p["z"]-best["ground_z"], 2) if best else None
            if not best or not -2 <= delta <= 12 or best["headroom"] < 6:
                stats[kind+"-review"] += 1
                out.writerow([p["label"], p["x"], p["y"], p["z"], *floors, delta,
                              best["headroom"] if best else "unknown"])
    print(dict(stats))
    keeper = next(p for p in points if p["label"] == "home-16075")
    assert (keeper["x"],keeper["y"],keeper["z"]) == (567,803,-670)
    approaches = [[591,793,-667],[576,734,-669],[591,754,-667],[570,805,-668]]
    segments = [{"label":str(a), "from":[*a[:2],a[2]+4], "to":[567,803,-666]} for a in approaches]
    geometry = probe("map/map-probe", map=BASE+"hole.map", points=[keeper], segments=segments)
    routes = [probe("nav-probe", nav=BASE+"hole.nav", arrival=a, points=[keeper]) for a in approaches]
    assert all(len(pair)==2 and all(r["complete"] for r in pair) for pair in routes)
    assert all(s["ground_hit"] and abs(s["ground_z"]+670)<2 and s["headroom"]>=10
               for s in geometry["points"][0]["samples"])
    assert not geometry["segments"][0]["blocked"]
    data = dict(map=geometry, routes=routes, approaches=approaches, hashes=hashes, coverage=stats)
    (dest / "keeper-geometry.json").write_bytes((json.dumps(data, indent=2)+"\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("grids", type=Path)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    check(args.grids, args.dest)
