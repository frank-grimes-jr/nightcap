"""Offline check of Restora's ordinary buffs, using the Dec 17 spell rows.

Only models the positive, single-target effects in spells.csv. No focuses,
combat simulation, special stacking commands or effective healing estimates.
Run with assertions enabled and Perl on PATH.
"""
import csv
from pathlib import Path
from statistics import mean
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPELLS = {}
with (HERE / "spells.csv").open() as stream:
    for key, name, slots in list(csv.reader(stream))[1:]:
        SPELLS[int(key)] = [tuple(map(int, s.split("/"))) for s in slots.split()]


def effects(spell, level):
    # Mob::CalcSpellEffectValue_formula, including positive maximum caps.
    growth = {100: 0, 101: level // 2, 102: level, 103: 2 * level,
              104: 3 * level, 109: level // 4, 110: level // 6, 4: 4 * level, 5: 5 * level}
    return {(slot, spa): min(base + growth[formula], cap or float("inf"))
            for slot, spa, base, formula, cap in SPELLS[spell]}


def apply(sequence, level):
    # Mob::CheckStackConflict on these rows. Ignore CurrentHPOnce (79).
    active = {}
    for spell in sequence:
        new = effects(spell, level)
        conflicts = []
        for old, current in active.items():
            shared = {k for k in current.keys() & new.keys() if k[1] != 79}
            if any(current[k] > new[k] for k in shared):
                break
            if shared:
                conflicts.append(old)
        else:
            for old in conflicts:
                del active[old]
            active[spell] = new
    return active


def totals(active):
    return tuple(sum(v for row in active.values() for (_, effect), v in row.items()
                     if effect == spa) for spa in (69, 1, 0, 15))


def verify():
    program = ('do "./server-mods/quests/ecommons/Matron_Restora.pl"; die $@ if $@; '
               'for (1..60) { print join(" ",bracket_buffs($_, 1)), "\\n" }')
    rows = subprocess.check_output(["perl", "-e", program], cwd=ROOT, text=True).splitlines()
    assert len(rows) == 60
    old = [(202, 26), (219, 263), (89, 421), (244, 422), (312, 423)]
    for level, row in enumerate(rows, 1):
        ids = list(map(int, row.split()))
        active = apply(ids, level)
        assert list(active) == ids, (level, ids, active)
        assert apply(ids * 2, level) == active
        prior = [278, *old[min(level // 10, 4)], 144 if level < 40 else 145,
                 697 if level < 20 else 174]
        assert apply(prior + ids, level) == active
        before, after = totals(apply(prior, level)), totals(active)
        delta = tuple(b - a for a, b in zip(before, after))
        expected = ((0, 0, 0, 0) if level < 50 else
                    (0, 65, 0, 0) if level < 60 else (150, 95, 2, 0))
        assert delta == expected, (level, before, after)
        if level in (40, 49, 50, 59, 60):
            print(level, "HP, raw AC, HP/tick, mana/tick", before, "->", after)
    # The quest must skip Clarity when the higher rank already exists.
    assert set(apply([1693, 174], 52)) == {174}
    for armor in (20, 1540):
        preferred = [armor, 1568, 1693]
        for seq in (preferred + ids, ids + preferred):
            assert set(apply(seq, 60)) == {278, 1559, *preferred}
    # Both caster levels are 60. Clarity II and Regrowth stay class upgrades.
    assert totals(active) == (400, 150, 14, 9)
    assert totals(apply(ids + [20, 1568, 1693], 60)) == (400, 170, 24, 11)
    # Existing Fortitude and Shield of Words on the prepared Monk trios.
    assert totals(apply([1539, 20] + prior, 60)) == (340, 165, 10, 9)
    assert totals(apply([1539, 20] + ids, 60)) == (400, 170, 14, 9)
    print("Saved durations only. No new fight results.")
    for study, plans in [
        ("obtainable", ["fitpalfirstplain", "fitdeepplain", "fitpallateplain"]),
        ("summit", ["preseven800", "preseven1200"]),
        ("step", ["magefull", "monkfull", "necrofull", "roguefull"]),
    ]:
        with (ROOT / f"docs/qa/kunark/{study}-trials.csv").open() as stream:
            trials = list(csv.DictReader(stream))
        for plan in plans:
            selected = [r for r in trials if r["plan"] == plan]
            keys = {(r["boss"], int(r["seed"])) for r in selected}
            bosses = {boss for boss, _ in keys}
            assert len(bosses) == 6 and len(selected) == 30
            assert keys == {(boss, seed) for boss in bosses for seed in range(11, 16)}
            hp = {int(r["start_hp"]) for r in selected}
            assert len(hp) == 1
            # Compare raw HP scale only. The saved prep may already overlap.
            print(plan, hp, f"150 HP = {15000 / min(hp):.2f}%",
                  f"mean duration {mean(float(r['seconds']) for r in selected):.1f}s")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use python without -O")
    verify()
