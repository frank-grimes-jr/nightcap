"""Compare weighted public spawn opportunities to captured Nightcap profiles.

Pass the input directory from the Fiery Defender audit and headered profile
rows (SELECT id,level,hp,maxdmg,attack_delay,npc_spells_id FROM npc_types).
Static comparisons only. No kill rate or spell damage simulation.
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from audit_hole import parse_reference
from kunark_hole import DOC, rows


def epic_drops(guards, fights, guaranteed, attempts=4):
    """Expected item rolls before distribution, given the captured OVH rules.

    Tables 12313 and 1921 have a single 35% item in pools 10815 and 3679.
    Neither is on the public single-roll list. GuardTome fills only a miss.
    """
    chance = .35
    miss = (1 - chance) ** attempts
    return dict(
        loot_attempts=attempts,
        dusty_tomes_per_hour=round(guards * (attempts * chance + (miss if guaranteed else 0)), 4),
        guards_with_tome_per_hour=round(guards * (1 if guaranteed else 1 - miss), 4),
        red_scales_per_hour=round(fights * attempts * chance, 4),
        fights_with_scales_per_hour=round(fights * (1 - miss), 4),
    )


def calculate(inputs, profiles):
    before = list(csv.DictReader((inputs / "points.tsv").read_text(encoding="utf-8-sig").splitlines(),
                                 delimiter="\t"))
    assert len(before) == 1200
    with profiles.open(encoding="utf-8-sig") as f:
        stats = {int(r["id"]): r for r in csv.DictReader(f, delimiter="\t") if r["id"].isdigit()}
    for child, parent in enumerate([39056, 39015, 39016, 39157, 39144, 39042], start=39200):
        stats[child] = stats[parent].copy()
    for npc, level, hp, dmg, delay, spells in [(39201,49,6474,139,20,3), (39202,52,8356,143,19,3),
                                              (39203,41,4529,127,24,8), (39204,45,6138,139,23,8)]:
        stats[npc].update(level=level, hp=hp, maxdmg=dmg, attack_delay=delay, npc_spells_id=spells)
    reference = parse_reference((inputs / "reference.html").read_text(encoding="latin1"))
    actual = rows(DOC / "points.tsv")
    received = {(tuple(int(r["ref_"+k]) for k in "yxz"), frozenset(r["names"].split("|")))
                for r in actual.values() if r["ref_group"]}
    expected = {(coords, frozenset(n)) for coords, n in reference.values() if any(n)}
    assert len(received) == 369 and received == expected, (received-expected,expected-received)
    old = [(int(r["npc"]), int(r["chance"]), int(r["seconds"])) for r in before if int(r["s_min"])<=1]
    new = [(int(n), int(c), int(r["seconds"])) for r in actual.values()
           for n,c in (opt.split(":") for opt in r["pool"].split())]

    def metrics(pools):
        total = Counter()
        hourly = Counter()
        for npc, chance, timer in pools:
            w = chance/100
            total['homes'] += w
            hourly[npc] += w * 3600 / timer
            if npc in (998809, 999240, 39167, 39166) or int(stats[npc]["level"]) < 2:
                continue
            r = stats[npc]
            total['level_2_plus'] += w
            total['hp'] += w*int(r['hp'])
            total['max_hit'] += w*int(r['maxdmg'])
            total['casters'] += w*bool(int(r['npc_spells_id']))
            total['level_55_plus'] += w*(int(r['level'])>=55)
        for k in ('hp', 'max_hit'):
            total['mean_'+k] = total.pop(k) / total['level_2_plus']
        return dict(**epic_drops(hourly[39024], hourly[39042] + hourly[39205], pools is new),
                    occupants={k:round(v,2) for k,v in sorted(total.items())},
                    rolls_per_hour={str(i):round(hourly[i],4) for i in
                                    [39024,39041,39042,39063,39069,39080,39082,39116,39138,39161,39205]})
    return {"reference_homes_matching_all_names":len(received), "before":metrics(old), "candidate":metrics(new)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("profiles", type=Path)
    args = parser.parse_args()
    print(json.dumps(calculate(args.inputs, args.profiles), indent=2))
