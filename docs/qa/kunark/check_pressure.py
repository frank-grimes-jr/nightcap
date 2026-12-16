"""Regression tests for the isolated Kunark healing and mixed-class trials."""
import unittest
import paired
import roles


class Pressure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = paired.read("pressure-trials.csv")
        cls.groups = paired.group_trials(cls.rows)
        cls.plans = {i["plan"]: i for i in paired.read("pressure-plans.csv")}
        cls.previous = {i["plan"]: i for i in paired.read("roles-plans.csv")}

    def test_trials(self):
        self.assertEqual(len(self.rows), 1560)
        self.assertEqual(self.groups.keys(), self.plans.keys())
        self.assertEqual(paired.read("pressure-summary.csv"),
                         [{k: str(v) for k, v in i.items()} for i in roles.summarize(self.rows)])
        for i in self.rows:
            self.assertFalse(i["missing"])
            self.assertEqual(i["casts840"], "0")
            self.assertGreaterEqual(int(i["min_gap"]), int(i["pace"]))
            self.assertEqual(i["classes"], self.plans[i["plan"]]["classes"])
            self.assertIn(i["pace"], ("800", "1200"))
            self.assertLessEqual(int(i["silenced_interrupts"]), int(i["interrupts"]))

    def test_equipment_and_aa(self):
        for k, p in self.plans.items():
            purchases = [tuple(map(int, v.split("/"))) for v in p["purchases"].split()]
            self.assertEqual(len(purchases), len(set(i for i, _ in purchases)))
            self.assertEqual(sum(cost for _, cost in purchases), int(self.groups[k][0]["aa"]))
            self.assertLessEqual(int(self.groups[k][0]["aa"]), int(p["budget"]))
            if k.startswith(("guard", "fix")):
                for field in ("gear", "classes", "purchases"):
                    self.assertEqual(p[field], self.previous[p["source"]][field])

    def test_mixed(self):
        for k, p in self.plans.items():
            if not k.startswith("mix"):
                continue
            for prefix in ("alt", "rmix", "ralt"):
                other = prefix + k[3:]
                for field in ("gear", "classes", "purchases", "pace"):
                    self.assertEqual(p[field], self.plans[other][field])
            activity = "stab_requests" if "stab" in k else "nuke_paid"
            self.assertGreater(sum(int(i[activity]) for i in self.groups["r" + k]), 0)
            self.assertGreater(sum(int(i["buttons"]) for i in self.groups["r" + k]), 0)

    def test_shared_budget(self):
        for k in self.groups:
            if not k.startswith("bmix"):
                continue
            alt = "balt" + k[4:]
            for field in ("gear", "classes", "purchases", "pace"):
                self.assertEqual(self.plans[k][field], self.plans[alt][field])
            ids = {int(z.split("/")[0]) for z in self.plans[k]["purchases"].split()}
            self.assertTrue({12706, 12707} <= ids)
            if "stab" in k:
                self.assertIn(287, ids)
                self.assertGreater(sum(int(i["stab"]) for i in self.groups[k]), 0)
                self.assertEqual(sum(int(i["stab"]) for i in self.groups[k[1:]]), 0)

    def test_heal_pairs(self):
        for k in self.groups:
            if not k.startswith("fix"):
                continue
            control = {(i["boss"], i["seed"]): i for i in self.groups[k]}
            for i in self.groups["guard" + k[3:]]:
                if i["boss"] not in ("108511", "108513"):
                    self.assertEqual(dict(i, plan=k), control[i["boss"], i["seed"]])


if __name__ == "__main__":
    unittest.main()
