"""Regression checks for the private six-dragon combat measurements."""
from collections import Counter
import unittest

import paired


class PairedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = paired.read("paired-trials.csv")
        cls.plans = paired.group_trials(cls.rows)
        cls.loadouts = {r["plan"]: r for r in paired.read("paired-plans.csv")}

    def test_coverage(self):
        self.assertEqual(len(self.plans), 119)
        self.assertEqual(self.plans.keys(), self.loadouts.keys())
        self.assertEqual(len(self.rows), 3570)
        self.assertEqual([{k: str(v) for k, v in row.items()} for row in paired.score(self.rows)],
                         paired.read("paired-summary.csv"))

    def test_reject_duplicate_or_missing_seed(self):
        group = self.plans["worn60"]
        for bad in [group[:-1], group[:-1] + group[:1]]:
            with self.assertRaises(ValueError):
                paired.group_trials(bad)

    def test_purchases(self):
        for plan, rows in self.plans.items():
            cfg = self.loadouts[plan]
            self.assertLessEqual(int(rows[0]["aa"]), int(cfg["budget"]))
            self.assertEqual(rows[0]["aa"], cfg["spent"])
            self.assertEqual(cfg["level"], "60")
        self.assertEqual(self.loadouts["worn60"]["spent"], "3402")
        self.assertEqual(self.loadouts["worn60"]["items"], "20")
        for name in ("worn60", "dungeon60", "helm60", "tier60"):
            self.assertEqual(self.loadouts[name]["set_id"], self.loadouts["low" + name]["set_id"])
        for name in ("ascend", "class", "pre", "partial", "peak"):
            self.assertEqual(self.loadouts["full" + name]["set_id"],
                             self.loadouts["limited" + name]["set_id"])

    def test_abilities(self):
        def total(plan, field):
            return sum(int(r[field]) for r in self.plans[plan])
        self.assertEqual(total("rogue1", "stab"), 0)
        self.assertGreater(total("chaotic", "stab"), 0)
        self.assertGreater(total("zerk1", "frenzy"), 0)
        self.assertEqual(total("nofist", "flying"), 0)
        self.assertGreater(total("monk1", "flying"), 0)
        self.assertGreater(total("canni1", "canni"), 0)
        self.assertEqual(total("sham", "canni"), 0)
        for pet in ("mage", "bst"):
            self.assertEqual(total(pet + "0", "pet"), 0)
            self.assertGreater(total(pet + "1", "pet"), 0)
            self.assertGreater(total(pet + "2", "care"), 0)

    def test_damage_focus_sources(self):
        names = ["noiv", "guardwiz1", "robeonly", "bothiv"]
        self.assertEqual([self.loadouts[n]["damage_iv"] for n in names], ["0", "1", "1", "2"])
        self.assertEqual(len({self.loadouts[n]["aa_id"] for n in names}), 1)
        def average(plan):
            rows = self.plans[plan]
            return sum(int(r["dd"]) for r in rows) / sum(int(r["hits"]) for r in rows)
        none, scale, robe, both = map(average, names)
        self.assertGreater(min(scale, robe), 1.5 * none)
        self.assertLess(abs(both / scale - 1), 0.05)

    def test_practice(self):
        controls = paired.read("paired-practice.csv")
        self.assertEqual(len(controls), 55)
        combos = Counter((r["plan"], int(r["seed"])) for r in controls)
        self.assertEqual(combos, Counter((k, seed) for k in {r["plan"] for r in controls}
                                         for seed in paired.SEEDS))
        self.assertTrue(all(r["seconds"] == "120" and r["aa"] == "200" for r in controls))


if __name__ == "__main__":
    unittest.main()
