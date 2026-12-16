"""Verify the private Kunark role trials from sanitized evidence."""
import paired
import roles
import unittest


class RoleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = paired.read("roles-trials.csv")
        cls.groups = paired.group_trials(cls.rows)
        cls.plans = {r["plan"]: r for r in paired.read("roles-plans.csv")}

    def test_coverage(self):
        self.assertEqual(self.groups.keys(), self.plans.keys())
        self.assertEqual(len(self.groups), 90)
        self.assertEqual(paired.read("roles-summary.csv"),
                         [{k: str(v) for k, v in i.items()} for i in roles.summarize(self.rows)])
        for r in self.rows:
            self.assertEqual(r["missing"], "")
            self.assertGreaterEqual(int(r["min_gap"]), int(r["pace"]))
            self.assertLessEqual(int(r["light_cost"]), int(r["heal_cost"]))
            if int(r["light_casts"]):
                self.assertIn(r["boss"], ["108511", "108513"])
                self.assertEqual(self.plans[r["plan"]]["adaptive"], "True")

    def test_rank_costs(self):
        for k, plan in self.plans.items():
            pairs = [tuple(map(int, z.split("/"))) for z in plan["purchases"].split()]
            self.assertEqual(len(pairs), len(set(i for i, _ in pairs)))
            self.assertEqual(sum(cost for _, cost in pairs), int(self.groups[k][0]["aa"]))
            self.assertLessEqual(int(self.groups[k][0]["aa"]), int(plan["budget"]))
        for role in ("pal", "monk"):
            ref = self.plans[role + "gear"]
            for key, rank in [("zero", 0), ("three", 3), ("five", 5), ("single", 6)]:
                case = self.plans[role + key]
                self.assertEqual(case["gear"], ref["gear"])
                self.assertEqual(int(case["wu"]), rank)
                self.assertEqual(case["other_hash"], ref["other_hash"])

    def test_counterfactuals(self):
        for role in ("pal", "monk", "shaman", "mind", "magician", "stab", "druid", "necro", "beast"):
            gear = self.plans[role + "gear"]
            pool = self.plans[role + "pool"]
            self.assertEqual(pool["purchases"], gear["purchases"])
            self.assertNotEqual(pool["gear"], gear["gear"])
            if role == "pal":
                continue
            window = self.plans[role + "window"]
            self.assertEqual(window["purchases"], gear["purchases"])
            self.assertEqual(window["gear"], gear["gear"])
            for series in ("gear", "window"):
                self.assertEqual(len(self.groups[role + series]), 30)

    def test_skill_ranks(self):
        for role, family, stat, ranks in [
            ("pal", "steel", "steel", [0, 1, 2]), ("monk", "steel", "steel", [0, 1, 2]),
            ("stab", "precision", "precise", [0, 3, 6]),
        ]:
            controls = [self.plans[role + family + str(i)] for i in ranks]
            self.assertEqual([int(p[stat]) for p in controls], ranks)
            self.assertEqual(len({p["control_hash"] for p in controls}), 1)
            self.assertEqual(len({p["gear"] for p in controls}), 1)

    def test_exclusions(self):
        def rank(i, **kwargs):
            return dict(rank_id=i, ability_id=i, next_rank_id=-1, rank=1, prereqs=[],
                        **({"name": "Combat Fury", "charges": 0, "grant_only": False} | kwargs))

        catalog = [rank(1), rank(2, grant_only=True), rank(3, charges=1),
                   rank(4, name="Glyph of Courage"), rank(5)]
        self.assertEqual(roles.order(catalog, [2, 3, 4, 5, 6]), [5, 1])


if __name__ == "__main__":
    unittest.main()
