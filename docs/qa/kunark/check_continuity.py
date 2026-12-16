"""Offline regression checks for the private Kunark armor release."""
from collections import Counter
from pathlib import Path
import csv
import unittest

import continuity


def read(suffix):
    path = Path(__file__).with_name("continuity-" + suffix + ".csv")
    with path.open(encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


class TestContinuity(unittest.TestCase):
    def test_scope(self):
        rows = continuity.load()
        ids = {int(row["id"]) for row in rows}
        self.assertEqual(len(ids), 304)
        self.assertEqual(len({i % 200000 for i in ids}), 76)
        self.assertEqual(ids, {i % 200000 + k * 200000 for i in ids for k in range(4)})
        for row in rows:
            old, new = continuity.states(row)
            self.assertEqual(new[0], 22)
            self.assertIn(int(row["slots"]), (4, 128, 4096, 131072, 262144, 524288))
            self.assertEqual(row["augslot3visible"], "1")
            self.assertEqual((row["itemclass"], row["augtype"]), ("0", "0"))
            if old[1:] != new[1:]:
                self.assertEqual(old[1:], [-1, 0, -1, 0])

    def test_fresh_classic_preserves_the_six_unset_focus_rows(self):
        changed = set()
        for row in continuity.load():
            before, after = continuity.states(row, fresh_classic=True)
            if (before, after) == continuity.states(row):
                continue
            self.assertEqual(before[1:], after[1:])
            self.assertEqual(before[1:3], [-1, 0])
            self.assertEqual((before[0], after[0]), (0, 22))
            changed.add(int(row["id"]))
        self.assertEqual(changed, {210913, 211668, 410913, 411668, 610913, 611668})
        bad = next(r for r in continuity.load() if int(r["id"]) in changed)
        with self.assertRaises(ValueError):
            continuity.states(dict(bad, focustype="6"), fresh_classic=True)

    def test_effects(self):
        effects = read("effects")
        self.assertEqual(Counter(int(v["effect"]) for v in effects),
                         {3537: 12, 3525: 12, 3513: 4, 2687: 8, 2191: 8})
        expected = {}
        for row in continuity.load():
            old, new = continuity.states(row)
            if old[1:] != new[1:]:
                expected[row["id"]] = max(new[1], new[3])
        self.assertEqual(expected, {r["id"]: int(r["effect"]) for r in effects})
        for r in effects:
            self.assertGreater(float(r["delta"]), 0)

    def test_sets(self):
        sets = {(int(x["primary"]), x["variant"]): x for x in read("sets")}
        self.assertEqual(len(sets), 80)
        for primary in range(1, 17):
            empty = sets[primary, "empty"]
            for label in ("heals", "damage", "scales", "melee"):
                self.assertGreaterEqual(int(sets[primary, label]["hp"]), int(empty["hp"]))
            self.assertGreater(int(sets[primary, "heals"]["heal_amount"]), int(empty["heal_amount"]))
            self.assertGreater(int(sets[primary, "damage"]["spell_damage"]), int(empty["spell_damage"]))

    def test_trial_coverage(self):
        trials = read("combat")
        self.assertEqual(len(trials), 385)
        counts = Counter((r["plan"], r["boss"], r["seed"]) for r in trials)
        self.assertEqual(len(counts), len(trials))
        self.assertTrue(all(int(r["boss"]) in (108509,108510,108511,108513,108517) for r in trials))
        for plan, boss, _ in counts:
            self.assertEqual({seed for k,b,seed in counts if k == plan and b == boss}, set("12345"))

    def test_position_controls(self):
        rows = read("practice")
        self.assertEqual(len(rows), 35)
        self.assertEqual(len({(r["plan"], r["seed"]) for r in rows}), 35)
        self.assertTrue(all(float(r["seconds"]) == 60 for r in rows))
        for plan in ("rogue1", "rogue2"):
            for side in ("front", "rear"):
                group = [r for r in rows if r["plan"] == plan + side]
                self.assertEqual(len(group), 5)
                self.assertEqual(sum(int(r["backstab"]) for r in group) > 0, side == "rear")
        self.assertGreater(sum(int(r["bow"]) for r in rows), 0)
        self.assertGreater(sum(int(r["frenzy"]) for r in rows), 0)

    def test_transactions(self):
        with self.assertRaises(ValueError):
            continuity.render("bad-host")
        for reverse in (False, True):
            sql = continuity.render("123456789abc", reverse)
            self.assertIn("Nightcap Kunark QA", sql)
            self.assertIn("augment_three<>0", sql)
            self.assertIn("Expansion:CurrentExpansion", sql)
            self.assertEqual(sql.count("UPDATE items"), 304)
            self.assertEqual(sql.count("ROW_COUNT()<>1"), 304)
            self.assertIn("ROLLBACK;\nEND//", sql)
            self.assertIn("COMMIT;\nEND//", continuity.render("123456789abc", reverse, True))


if __name__ == "__main__":
    unittest.main()
