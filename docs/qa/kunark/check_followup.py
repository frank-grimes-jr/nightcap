"""Offline checks for the corrected six-dragon series."""
import unittest

import paired


class FollowupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = paired.read("followup-trials.csv")
        cls.plans = paired.group_trials(cls.raw)
        cls.results = {r["plan"]: r for r in paired.read("followup-summary.csv")}

    def test_pairs(self):
        self.assertEqual(len(self.plans), 89)
        self.assertEqual(len(self.raw), 2670)
        self.assertEqual(self.results.keys(), self.plans.keys())
        for score in paired.score(self.raw):
            expected = self.results[score["plan"]]
            for key, value in score.items():
                self.assertEqual(str(value), expected[key])

    def test_grip_and_shield(self):
        for r in self.raw:
            if r["main"] == "611050":
                self.assertEqual((r["damage"], r["delay"], r["shield"]), ("30", "30", "1"))
            elif r["main"] == "605606":
                self.assertEqual((r["damage"], r["delay"], r["shield"]), ("84", "50", "0"))
        self.assertEqual(self.plans["worn"][0]["main"], "611050")
        self.assertEqual(self.plans["zerk"][0]["main"], "605606")
        self.assertEqual(self.plans["shield"][0]["shield"], "1")

    def test_budget_and_arms(self):
        for plan, spent in {"worn": 3402, "p2800": 2800, "p3000": 2999, "moreholy": 2809,
                            "lessholy": 2990, "monk": 200, "mnkwu": 194, "rogue": 500,
                            "zerk": 403, "tap": 200, "sham": 200}.items():
            self.assertEqual(int(self.results[plan]["aa"]), spent)
        for key in ("rogueauto", "zerkauto"):
            self.assertEqual(int(self.results[key]["stab"]) + int(self.results[key]["frenzy"]), 0)
        self.assertEqual(self.results["mnkmend"]["mends"], "0")
        self.assertGreater(int(self.results["monk"]["buttons"]), int(self.results["mnkone"]["buttons"]))

    def test_tap_events(self):
        for plan in ("tap", "simple", "nodmg", "nocost", "noheal", "plain"):
            rows = self.plans[plan]
            self.assertGreater(sum(int(r["taps"]) for r in rows), 0)
            for row in rows:
                restored = int(row["tap_restored"])
                self.assertLessEqual(restored, int(row["tap_missing"]))
                self.assertLessEqual(restored, int(row["tap_requested"]))
                if plan in ("simple", "plain"):
                    self.assertEqual(row["tap_damage"], row["tap_requested"])
                if plan == "noheal":
                    self.assertEqual(restored, 0)
            for name in ("tap_damage", "tap_restored", "tap_requested"):
                self.assertEqual(sum(int(r[name]) for r in rows), int(self.results[plan][name]))

    def test_pet_and_shaman_controls(self):
        for pet in ("mage", "bst"):
            self.assertEqual(self.results[pet]["pet_care"], "0")
            self.assertGreater(float(self.results[pet + "care"]["pet_uptime"]),
                               float(self.results[pet]["pet_uptime"]))
        self.assertEqual(self.results["nocan"]["canni"], "0")
        self.assertEqual(self.results["nobane"]["bane"], "0")
        self.assertGreater(int(self.results["sham"]["canni"]), 0)


if __name__ == "__main__":
    unittest.main()
