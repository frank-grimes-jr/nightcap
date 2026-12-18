"""Compare a public Hole content snapshot with the TAKP Hole spawn group index."""
import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

RADIUS = 12  # 3D units. Allow rounding and different floor offsets, not whole rooms.
CUSTOM = {"instance_keeper", "a_waypoint"}


def key(name):
    return name.lower().strip("#_")


def read_tsv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def parse_reference(page):
    groups = re.findall(r'href=spawngroup.php\?id=(\d+)>[^<]*</a> \((-?\d+) / (-?\d+) / (-?\d+)\)'
                        r'[^<]*<ul>(.*?)</ul>', page, re.S)
    points = {}
    for i, (group, y, x, z, body) in enumerate(groups):
        options = re.findall(r'href=npc.php\?id=\d+>([^<]*)</a>, chance (\d+)% \(level (\d+)\)', body)
        if not options or len(options) != body.count("href=npc.php"):
            raise ValueError("Unparsed NPC option in group " + group)
        points[i] = ((int(y), int(x), int(z)), {key(name) for name, _, _ in options})
    if len(points) < 300 or len(points) != page.count("href=spawngroup.php"):
        raise ValueError("Incomplete reference")
    return points


def live_points(rows):
    coords, names, routes, gated = {}, defaultdict(set), {}, set()
    pools = Counter()
    for row in rows:
        if any(int(row[k]) for k in ("version", "disabled", "flags", "cond", "min_time", "max_time")):
            raise ValueError("Review conditional point " + row["point"])
        p = int(row["point"])
        if any(int(row[k + "_min"]) > 1 or int(row[k + "_max"]) == 0 for k in ("s", "e")):
            gated.add(p)
            continue
        coords[p] = tuple(float(row["loc_" + a]) for a in "yxz")
        names[p].add(key(row["name"]))
        routes[p] = int(row["grid"])
        pools[p] += int(row["chance"])
    return {p: (coords[p], names[p]) for p in coords}, routes, sorted(gated), pools


def match(actual, ref, radius):
    # Pair closest points first. Do not let one crowded room satisfy multiple homes.
    edges = sorted((math.dist(a, b), p, q) for p, (a, names) in actual.items()
                   if not names & CUSTOM for q, (b, _) in ref.items() if math.dist(a, b) <= radius)
    paired, taken = {}, set()
    for distance, p, q in edges:
        if p not in paired and q not in taken:
            paired[p] = (q, distance)
            taken.add(q)
    return paired, sorted(set(ref) - taken)


def describe(names):
    return "|".join(n or "(unnamed)" for n in sorted(names))


def compare(actual, ref, routes, grids, pools, dest):
    pairs, missing = match(actual, ref, RADIUS)
    counts = Counter()
    with (dest / "points.tsv").open("w", encoding="utf8", newline="") as stream:
        out = csv.writer(stream, delimiter="\t", lineterminator="\n")
        out.writerow(["spawn", "loc_y", "loc_x", "loc_z", "grid", "waypoints", "pool_total",
                      "nightcap_names", "result", "distance", "reference_names"])
        for p, (pos, names) in sorted(actual.items()):
            q, dist = pairs.get(p, (None, None))
            others = ref[q][1] if q is not None else set()
            if names & CUSTOM:
                result = "service"
            elif q is None:
                result = "unpaired"
            elif names == others:
                result = "same names"
            elif names & others:
                result = "partial"
            else:
                result = "different"
            counts[result] += 1
            out.writerow([p, *pos, routes[p], grids[routes[p]], pools[p], describe(names),
                          result, round(dist, 2) if dist is not None else "-", describe(others) or "-"])
    with (dest / "reference-gaps.tsv").open("w", encoding="utf8", newline="") as stream:
        out = csv.writer(stream, delimiter="\t", lineterminator="\n")
        out.writerow(["reference_y", "reference_x", "reference_z", "names", "nearest_spawn", "distance"])
        for q in missing:
            pos, names = ref[q]
            dist, p = min((math.dist(pos, a), p) for p, (a, n) in actual.items() if not n & CUSTOM)
            out.writerow([*pos, describe(names), p, round(dist, 2)])
    return dict(counts), len(missing)


def by_name(points):
    result = defaultdict(list)
    for pos, names in points.values():
        for name in names:
            result[name].append(pos)
    return result


def audit(inputs, dest):
    rows = read_tsv(inputs / "points.tsv")
    actual, routes, gated, pools = live_points(rows)
    grids = Counter(int(r["grid_id"]) for r in read_tsv(inputs / "grids.tsv") if r["number"] != "NULL")
    reference = parse_reference((inputs / "reference.html").read_text(encoding="utf-8"))
    if actual.get(16075) != ((-179, 266, -290.38), {"keeper_of_the_tombs"}):
        raise ValueError("Review changed Keeper preimage")
    actual[16075] = ((803, 567, -670), {"keeper_of_the_tombs"})
    results, missing = compare(actual, reference, routes, grids, pools, dest)
    left, right = by_name(actual), by_name(reference)
    with (dest / "names.tsv").open("w", encoding="utf8", newline="") as stream:
        out = csv.writer(stream, delimiter="\t", lineterminator="\n")
        out.writerow(["name", "nightcap_points", "reference_points", "paired_within_12",
                      "nearest_3d", "nightcap_if_single", "reference_if_single"])
        for name in sorted(left.keys() | right.keys()):
            a, b = left.get(name, []), right.get(name, [])
            pairs, _ = match({i:(p,{name}) for i,p in enumerate(a)},
                             {i:(p,{name}) for i,p in enumerate(b)}, RADIUS)
            distances = [math.dist(x,y) for x in a for y in b]
            out.writerow([name or "(unnamed)", len(a), len(b), len(pairs),
                          round(min(distances), 2) if distances else "",
                          a[0] if len(a)==1 else "-", b[0] if len(b)==1 else "-"])
    paths = set(routes.values()) - {0}
    summary = dict(files={f: hashlib.sha256((inputs / f).read_bytes()).hexdigest()
                         for f in ("points.tsv", "grids.tsv", "reference.html")},
                   points=len(actual), reference=len(reference), gated=gated, results=results,
                   unpaired_reference=missing, active_routes=len(paths),
                   patrol_points=sum(bool(g) for g in routes.values()),
                   waypoints=sum(grids[g] for g in paths), short_routes=sorted(g for g in paths if grids[g]<2),
                   pool_totals=Counter(pools.values()),
                   paired_by_radius={r:len(match(actual, reference, r)[0]) for r in (5,12,25)})
    (dest / "summary.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf8")
    print(json.dumps(summary))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    if args.inputs.resolve() == args.dest.resolve():
        parser.error("Use a separate output directory")
    args.dest.mkdir(exist_ok=True, parents=True)
    audit(args.inputs, args.dest)
