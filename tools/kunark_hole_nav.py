"""Probe local round trips for progression, named and corrected homes on the retained Hole mesh."""
import json
from hole_terrain import BASE, probe
from kunark_hole import DOC, rows


def check():
    homes = rows(DOC / "points.tsv")
    report = {}
    offsets = [(10, 0), (-10, 0), (0, 10), (0, -10), (10, 10), (-10, 10), (10, -10), (-10, -10)]
    for spawn in [15782, 15892, 15848, 15901, 15932, 15952, 15965, 15964, 15992, 15882,
                  15849, 16075, 9310000, 15787, 15836, 15730, 15747, 15935, 21904,
                  15989, 15805, 16068, 21788, 21812]:
        x, y, z = (float(homes[spawn]["loc_"+k]) for k in "xyz")
        points = [dict(label=str(i), x=x+dx, y=y+dy, z=z) for i, (dx, dy) in enumerate(offsets)]
        trips = probe("nav-probe", nav=BASE+"hole.nav", arrival=[x,y,z], points=points)
        valid = []
        for p in points:
            pair = [t for t in trips if t["label"] == p["label"]]
            if len(pair) == 2 and all(t["complete"] and not t["teleports"] and
                                      not t["stuck"] and t["length"] < 40 for t in pair):
                valid.append(dict(approach=[p["x"], p["y"], p["z"]],
                                  lengths=[round(t["length"], 2) for t in pair]))
        report[spawn] = min(valid, key=lambda r: sum(r['lengths'])) if valid else None
    return report


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True, indent=2))
