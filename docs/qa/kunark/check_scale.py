"""Regression checks for private pre-VP scaling and timing diagnostics."""
import unittest
import paired
import roles


class ScaleTrials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = paired.read("scale-trials.csv")
        cls.groups = paired.group_trials(cls.rows)
        cls.plans = {i["plan"]: i for i in paired.read("scale-plans.csv")}
        cls.base = {i["plan"]: i for i in paired.read("entry-plans.csv")}

    def test_native(self):
        self.assertEqual(len(self.rows), 1500)
        self.assertEqual(self.groups.keys(), self.plans.keys())
        self.assertEqual(paired.read("scale-summary.csv"),
                         [{k: str(v) for k, v in i.items()} for i in roles.summarize(self.rows)])
        for i in self.rows:
            plan = self.plans[i["plan"]]
            self.assertEqual(i["classes"], plan["classes"])
            self.assertFalse(i["missing"])
            self.assertEqual(i["pace"], plan["pace"])
            self.assertGreaterEqual(int(i["min_gap"]), int(i["pace"]))
            self.assertLessEqual(int(i["last_silence_ms"]), 10000)
            self.assertLessEqual(int(i["final_acid"]) + int(i["final_melee"]), int(i["final_loss"]))

    def test_replay(self):
        refs = {(i["plan"], i["boss"], i["seed"]): i for i in paired.read("entry-trials.csv")}
        for k, p in self.plans.items():
            if p["variant"] not in ("full", "normal"):
                continue
            for row in self.groups[k]:
                previous = refs[p["source"] if p["variant"] == "full" else k, row["boss"], row["seed"]]
                self.assertEqual({field: row[field] for field in previous},
                                 dict(previous, plan=k, runner=row["runner"]))

    def test_costs(self):
        for k, p in self.plans.items():
            self.assertEqual(p["purchases"], self.base[p["source"]]["purchases"])
            costs = [tuple(map(int, v.split("/"))) for v in p["purchases"].split()]
            self.assertEqual(len(costs), len(set(i for i, _ in costs)))
            self.assertEqual(sum(cost for _, cost in costs), int(self.groups[k][0]["aa"]))
            self.assertLessEqual(int(self.groups[k][0]["aa"]), int(p["budget"]))

    def test_grade_and_slots(self):
        allowed = {int(i["id"]) % 200000 for i in paired.read("combat.csv") if i["table"] == "items"}
        sources = {int(i["base"]) for i in paired.read("entry-sources.csv")}
        for k, p in self.plans.items():
            kit = p["gear"].split()
            prior = self.base[p["source"]]["gear"].split()
            self.assertEqual(len(kit), 20)
            points = 0
            for now, ref in zip(kit, prior):
                n, *sockets = map(int, now.split("+"))
                old, *original = map(int, ref.split("+"))
                self.assertIn(n, (old, old % 200000))
                self.assertIn(n % 200000, sources)
                self.assertEqual(sockets, original)
                points += n >= 200000 and n % 200000 in allowed
            self.assertEqual(points, int(p["qualified"]))
            self.assertEqual(p["off"] == "1", p["variant"] == "stats")
            if p["variant"] == "stats":
                self.assertEqual(kit, prior)
                self.assertEqual(points, 4)

    def test_disciplines(self):
        for r in self.rows:
            p = self.plans[r["plan"]]
            self.assertLessEqual(set(filter(None, r["disc_ids"].split("/"))), {p["disc"], "4670"})
            self.assertEqual(int(r["discs"]), int(r["primary_starts"]) + int(r["fort_starts"]))
            if int(r["primary_starts"]):
                self.assertGreater(int(r["disc_timer"]), 0)
        for k, p in self.plans.items():
            if p["rescue"] == "1":
                self.assertEqual(p["classes"], "1/2/9")
                self.assertTrue(any(int(i["fort_starts"]) and int(i["primary_starts"]) for i in self.groups[k]))

    def test_stock(self):
        items = paired.read("scale-stock.csv")
        by_id = {int(i["id"]): i for i in items}
        self.assertEqual(len(by_id), 536)
        for n, row in by_id.items():
            if n >= 600000:
                continue
            next_row = by_id[n + 200000]
            for k in "classes races slots reqlevel delay worneffect".split():
                self.assertEqual(row[k], next_row[k])
            for k in "hp mana ac attack healamt spelldmg mr fr cr pr dr damage".split():
                self.assertGreaterEqual(int(next_row[k]), int(row[k]))


if __name__ == "__main__":
    unittest.main()
