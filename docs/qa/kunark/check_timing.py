import unittest
import paired
import roles


class Timing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = paired.read("timing-trials.csv")
        cls.g = paired.group_trials(cls.rows)
        cls.p = {p["plan"]: p for p in paired.read("timing-plans.csv")}
        cls.ref = {(r["plan"], r["boss"], r["seed"]): r for r in paired.read("step-trials.csv")}

    def test_matrix(self):
        self.assertEqual(len(self.rows), 1920)
        self.assertEqual(len(self.p), 64)
        self.assertEqual(self.g.keys(), self.p.keys())
        self.assertEqual(paired.read("timing-summary.csv"),
                         [{k: str(v) for k, v in i.items()} for i in roles.summarize(self.rows)])
        for k, group in self.g.items():
            self.assertEqual({(r["boss"], int(r["seed"])) for r in group},
                             {(b, n) for b in paired.DRAGONS for n in range(11, 16)})
            for r in group:
                self.assertEqual(r["classes"], self.p[k]["classes"])
                self.assertFalse(r["missing"])
                self.assertEqual(r["pace"], self.p[k]["pace"])
                self.assertGreaterEqual(int(r["min_gap"]), int(r["pace"]))
                self.assertGreaterEqual(int(r["gap_excess"]), 0)

    def test_controls(self):
        controls = {"tier0": "monkpolish", "tier7": "monkfull"}
        for role in ("mage", "monk", "necro", "rogue"):
            controls.update({role+"1200": role+"slow", role+"800": role+"full",
                             "late"+role: role+"full"})
        for key, source in controls.items():
            for r in self.g[key]:
                if r["boss"] == "108511" and (key.startswith("late") or key.endswith("800")):
                    continue
                ref = self.ref[source, r["boss"], r["seed"]]
                self.assertEqual({field: r[field] for field in ref},
                                 dict(ref, plan=key, runner=r["runner"]))

    def test_spend_and_sources(self):
        pool = {int(i["base"]) for i in paired.read("entry-sources.csv")} | {4553, 4556}
        for k, p in self.p.items():
            spend = [tuple(map(int, i.split("/"))) for i in p["purchases"].split()]
            self.assertEqual(len(spend), len(dict(spend)))
            self.assertEqual({int(r["aa"]) for r in self.g[k]}, {sum(dict(spend).values())})
            self.assertLessEqual(sum(dict(spend).values()), int(p["budget"]))
            self.assertEqual(len(p["gear"].split()), 20)
            self.assertEqual(p["gear"].count("+"), 5)
            self.assertTrue(all(int(i) % 200000 in pool for i in p["gear"].replace("+", " ").split()))

    def test_foundations(self):
        common = self.p["equalwar800"]
        for role in ("war", "pal", "sk", "rng", "brd"):
            for pace in ("800", "1200"):
                k = "equal"+role+pace
                self.assertEqual(self.p[k]["gear"], common["gear"])
                self.assertEqual(self.p[k]["purchases"], common["purchases"])
                self.assertEqual(self.g[k][0]["aa"], "2687")
                self.assertEqual(self.p[k]["poll"], "1")

    def test_gear(self):
        for n in range(8):
            p = self.p["tier"+str(n)]
            self.assertEqual(p["purchases"], self.p["tier0"]["purchases"])
            self.assertEqual(p["qualified"], "4")
            for slot, (before, after) in enumerate(zip(self.p["tier0"]["gear"].split(),
                                                       p["gear"].split()), 1):
                extra = 200000 if n & {7: 1, 9: 2, 13: 4}.get(slot, 0) else 0
                item, *sockets = before.split("+")
                self.assertEqual(after.split("+"), [str(int(item)+extra)] + sockets)

    def test_fire(self):
        for role in ("mage", "monk", "necro", "rogue"):
            for lo, hi in (("jacinth"+role, "diamond"+role), ("plain"+role, role+"800")):
                self.assertEqual(self.p[lo]["purchases"], self.p[hi]["purchases"])
                fields = ("start_hp", "ac")
                for k in fields:
                    self.assertEqual({i[k] for i in self.g[lo]}, {i[k] for i in self.g[hi]})
                self.assertGreater(int(self.g[hi][0]["fr"]), int(self.g[lo][0]["fr"]))


if __name__ == "__main__":
    unittest.main()
