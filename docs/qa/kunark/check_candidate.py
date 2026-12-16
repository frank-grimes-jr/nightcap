"""Compare the private role candidate with the exact prior plan and seed."""
import unittest
import paired
import roles


def key(r):
    return r["plan"], r["boss"], r["seed"]


class Candidate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = paired.read("candidate-trials.csv")
        cls.groups = paired.group_trials(cls.rows)
        cls.old = {key(r): r for r in paired.read("roles-trials.csv")}
        cls.plans = {r["plan"]: r for r in paired.read("roles-plans.csv")}

    def test_coverage(self):
        self.assertEqual(len(self.groups), 58)
        self.assertEqual(len(self.rows), 1740)
        self.assertEqual(paired.read("candidate-summary.csv"),
                         [{k: str(v) for k, v in i.items()} for i in roles.summarize(self.rows)])

    def test_inputs(self):
        for r in self.rows:
            prior = self.old[key(r)]
            self.assertFalse(r["missing"])
            self.assertGreaterEqual(int(r["min_gap"]), int(r["pace"]))
            for field in "aa classes pace start_hp hp_start mana_start heal sd haste main ac damage delay shield".split():
                self.assertEqual(r[field], prior[field], (key(r), field))
            plan = self.plans[r["plan"]]
            self.assertEqual(sum(int(p.split("/")[1]) for p in plan["purchases"].split()), int(r["aa"]))
            self.assertLessEqual(int(r["aa"]), int(plan["budget"]))

    def test_monk(self):
        for r in self.rows:
            if "7" in r["classes"].split("/"):
                self.assertEqual(dict(r, runner=""), dict(self.old[key(r)], runner=""), key(r))

    def test_non_monk_outcomes(self):
        rows = [r for r in self.rows if "7" not in r["classes"].split("/")]
        self.assertEqual(len(rows), 1410)
        wins = [r for r in rows if r["outcome"] == "npc_death"]
        self.assertEqual(len(wins), 34)
        self.assertEqual({r["boss"] for r in wins}, {"108509"})
        self.assertEqual(sum(int(r["mana"]) < 200 for r in rows), 751)
        for plan in ("magicianrobe800", "beastblade", "shamanblade"):
            current = self.groups[plan]
            previous = [self.old[key(r)] for r in current]

            def ratio(group, field):
                return sum(float(r[field]) for r in group) / sum(float(r["seconds"]) for r in group)

            for field in ("pet", "pet_seconds"):
                self.assertGreater(ratio(current, field), ratio(previous, field))


if __name__ == "__main__":
    unittest.main()
