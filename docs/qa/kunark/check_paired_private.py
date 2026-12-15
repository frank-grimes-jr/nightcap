"""Recheck private source snapshots against the public scorecard without exporting identities."""
from collections import defaultdict
import json
from pathlib import Path
import re

import paired


def load(folder, name):
    return json.loads((folder / (name + ".json")).read_bytes())


def equipment(build):
    return sorted((i["slot"], i["id"], sorted((a["socket"], a["id"]) for a in i["augments"]))
                  for i in build["equipment"])


def verify():
    root = paired.HERE.parents[2]
    folder = root / "artifacts/realm/balance/round8"
    common = root / "server-mods/code/common"
    level = {int(r): int(n) for r, n in re.findall(
        r"\{(\d+), \d+, \d+, \d+, (\d+)\}", (common / "nightcap_aa_policy.h").read_text())}
    era = {int(r): int(n) for r, n in re.findall(
        r"\{(\d+), (\d+)\}", (common / "personal_era_policy.h").read_text().split("AARanks[] = {")[1])}
    ranks = load(folder, "series8-ranks")
    costs = load(folder, "native-costs")
    database = load(folder, "costs")
    assert costs == {**database, "49998": 0}
    inputs = {}
    for run in ("round8", "next8", "guard8", "gear8", "last8", "focus8", "direct8"):
        inputs.update(load(folder, run))
    plans = paired.read("paired-plans.csv")
    assert set(ranks) == inputs.keys() == {r["plan"] for r in plans}
    sets, allocations = {}, {}
    for row in plans:
        name = row["plan"]
        build = inputs[name]["builds"][0]
        bought = ranks[name]
        assert len(set(bought)) == len(bought) and set(bought) <= set(build["aa_rank_ids"])
        assert all(0 < level[i] <= build["level"] and 0 <= era[i] <= 1 for i in bought)
        assert sum(costs[str(i)] for i in bought) == int(row["spent"]) <= build["aa_budget"]
        eq = equipment(build)
        assert sets.setdefault(row["set_id"], eq) == eq
        assert allocations.setdefault(row["aa_id"], sorted(bought)) == sorted(bought)
        assert len({s for s, _, _ in eq}) == len(eq) == int(row["items"])
        assert int(row["damage_iv"]) == sum((item == 601629) + sum(a == 609603 for _, a in aug)
                                            for _, item, aug in eq)
    worn = equipment(inputs["worn60"]["builds"][0])
    captured = equipment(load(folder.parent / "round5", "inputs")["worn60"]["builds"][0])
    assert worn == [v for v in captured if 1 <= v[0] <= 20]
    assert ranks["worn60"] == [r["rank_id"] for r in load(folder.parent / "round6", "accepted6")]
    families = defaultdict(list)
    for line in (folder / "slotcheck.tsv").read_text().splitlines():
        item, *values = line.split()
        families[int(item) % 200000].append(values)
    assert len(families) == 76
    for variants in families.values():
        assert len(variants) == 4
        assert all(v[2:4] == ["22", "1"] for v in variants)
        assert len({tuple(v[:5] + v[6:]) for v in variants}) == 1
    print(len(plans), "plans,", len(costs), "ranks and", len(families), "armor families verified")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions are required")
    verify()
