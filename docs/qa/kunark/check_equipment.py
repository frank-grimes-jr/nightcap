from pathlib import Path
import csv
from collections import defaultdict
from statistics import median

BOSSES = {102112, 89154, 91093}


def read_snapshot(root, era):
    paths = defaultdict(set)
    with (root / f"routes{era}.tsv").open(encoding="utf8") as stream:
        for zone, npc, name, level, item in csv.reader(stream, delimiter="\t"):
            paths[int(item)].add((int(level), zone, int(npc), name))
    with (root / f"items{era}.tsv").open(encoding="utf8") as stream:
        items = {int(r["id"]): r for r in csv.DictReader(stream, delimiter="\t")}
    return paths, items


def counts(routes, items, era, scope):
    rows = []
    for base, paths in routes.items():
        row = items.get(base + 600000)
        if not row or int(row["reqlevel"]) > (60 if era else 50):
            continue
        peak = any(z == "veeshan" for _, z, _, _ in paths)
        if scope == "bosses":
            if not any(n in BOSSES for _, _, n, _ in paths):
                continue
        elif min(paths)[0] < 56 or peak != (scope == "peak"):
            continue
        rows.append(row)

    def positive(key):
        return [int(r[key]) for r in rows if int(r[key]) > 0]

    medians = [median(positive(key) or [0]) for key in ("hp", "mana", "healamt", "spelldmg")]
    effects = sum(max(int(r["focuseffect"]), int(r["worneffect"])) > 0 for r in rows)
    return len(rows), *medians, len(positive("attack")), effects


def check(root):
    classic, old = read_snapshot(root, 0)
    routes, items = read_snapshot(root, 1)
    assert len(routes) == 1122 and len(items) == 4305
    assert len(set(routes) & set(classic)) == 226
    assert sum(map(len, routes.values())) == 16882
    assert counts(classic, old, 0, "outside") == (155, 60, 60, 25, 20, 9, 12)
    assert counts(routes, items, 1, "outside") == (114, 70, 70, 15, 10, 1, 7)
    assert counts(routes, items, 1, "peak") == (131, 260, 240, 20, 20, 21, 21)
    assert counts(routes, items, 1, "bosses") == (44, 80, 100, 20, 15, 1, 4)
    complete = 0
    for base in routes:
        rows = [items[base + off] for off in (0, 200000, 400000, 600000) if base + off in items]
        assert len(rows) in (1, 4), base
        complete += len(rows) == 4
        for key in ("hp", "mana", "healamt", "spelldmg", "ac", "attack", "damage", "haste",
                    "heroic_str", "heroic_dex", "heroic_int", "heroic_wis"):
            values = [int(row[key]) for row in rows]
            assert values == sorted(values), (base, key)
            if key in ("hp", "mana", "healamt", "spelldmg"):
                assert all(x <= 0 or x == values[0] or x % 5 == 0 for x in values), (base, key)
    assert complete == 1061
    print("Verified 1,122 base items, 4,305 definitions and four progression samples")


if __name__ == "__main__":
    import sys
    check(Path(sys.argv[1]))
