"""Verify isolated Kunark progression, discipline and mixed-kit tests."""
import unittest
import paired
import roles


class StepTrials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = paired.read("step-trials.csv")
        cls.groups = paired.group_trials(cls.rows)
        cls.plans = {p["plan"]: p for p in paired.read("step-plans.csv")}

    def test_matrix(self):
        self.assertEqual(len(self.rows), 1410)
        self.assertEqual(self.groups.keys(), self.plans.keys())
        self.assertEqual(paired.read("step-summary.csv"),
                         [{k: str(v) for k, v in i.items()} for i in roles.summarize(self.rows)])
        for i in self.rows:
            p = self.plans[i["plan"]]
            self.assertEqual(i["classes"], p["classes"])
            self.assertFalse(i["missing"])
            self.assertEqual(i["pace"], p["pace"])
            self.assertGreaterEqual(int(i["min_gap"]), int(i["pace"]))
            self.assertEqual(int(i["hot"]), int(p["hot"]) if i["boss"] == "108513" else 0)
            self.assertEqual(int(i["stab_checks"]), sum(int(i[k]) for k in ("behind", "frontal_full", "frontal_min")))
            self.assertEqual(int(i["unmatched_stab"]), 0)

    def test_replay(self):
        previous = {(i["plan"], i["boss"], i["seed"]): i for i in paired.read("scale-trials.csv")}
        for k in ("monk", "rogue", "mage", "necro"):
            for suffix in ("full", "after", "during"):
                for i in self.groups[k + suffix]:
                    if suffix != "full" and i["boss"] in ("108511", "108513"):
                        continue
                    ref = previous[k + "full", i["boss"], i["seed"]]
                    self.assertEqual({field: i[field] for field in ref},
                                     dict(ref, plan=i["plan"], runner=i["runner"]))

    def test_spend(self):
        for k, p in self.plans.items():
            costs = [tuple(map(int, v.split("/"))) for v in p["purchases"].split()]
            ids = {i for i, _ in costs}
            self.assertEqual(len(costs), len(ids))
            self.assertEqual(sum(cost for _, cost in costs), int(self.groups[k][0]["aa"]))
            self.assertLessEqual(int(self.groups[k][0]["aa"]), int(p["budget"]))
            if "9" in p["classes"].split("/"):
                self.assertIn(287, ids)
            if "7" in p["classes"].split("/"):
                self.assertTrue({12706, 12707} <= ids)

    def test_pre_vp(self):
        sources = {int(i["base"]) for i in paired.read("entry-sources.csv")} | {4553, 4556}
        for k, p in self.plans.items():
            self.assertEqual(len(p["gear"].split()), 20)
            self.assertEqual(p["gear"].count("+"), 5)
            for slot in p["gear"].split():
                for item in slot.split("+"):
                    self.assertIn(int(item) % 200000, sources)
            if p["mode"] == "shared":
                self.assertEqual(p["gear"], self.plans["wc800"]["gear"])
                self.assertEqual(self.groups[k][0]["aa"], "3304")
            else:
                self.assertEqual(p["purchases"], self.plans[p["source"] + "full"]["purchases"])

    def test_step(self):
        for k in ("monk", "mage", "rogue", "necro"):
            for suffix, value in (("start", 1), ("middle", 3), ("polish", 4), ("full", 4)):
                p = self.plans[k + suffix]
                self.assertEqual(int(p["used"]), value)
                if suffix in ("polish", "full"):
                    self.assertEqual(p["bridge"], "0")

    def test_shaman(self):
        for k in ("ws800", "ws1200", "ms800", "ms1200"):
            for prefix in ("reserve", "first"):
                self.assertEqual(self.plans[prefix + k]["purchases"], self.plans[k]["purchases"])
                self.assertTrue(any(int(i["slow_starts"]) for i in self.groups[prefix + k]))


if __name__ == "__main__":
    unittest.main()
