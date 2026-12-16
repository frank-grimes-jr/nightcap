"""Regression checks on private native VP evidence. No server access."""
import unittest

import paired
import roles


class Summit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = paired.read("summit-trials.csv")
        cls.plans = {p["plan"]: p for p in paired.read("summit-plans.csv")}
        cls.extended = {k for k, p in cls.plans.items() if p["limit"] == "1800"}
        cls.groups = paired.group_trials(cls.rows, extended=cls.extended)

    def test_matrix(self):
        self.assertEqual(len(self.rows), 1980)
        self.assertEqual(len(self.plans), 66)
        self.assertEqual(self.plans.keys(), self.groups.keys())
        self.assertEqual(paired.read("summit-summary.csv"),
                         [{k: str(v) for k, v in i.items()}
                          for i in roles.summarize(self.rows, extended=self.extended)])
        for r in self.rows:
            p = self.plans[r["plan"]]
            for field in ("pace", "classes", "limit"):
                self.assertEqual(r[field], p[field])
            self.assertFalse(r["missing"])
            self.assertGreaterEqual(int(r["min_gap"]), int(r["pace"]))
            self.assertEqual(r["aa"], p["budget"])

    def test_costs(self):
        for name, p in self.plans.items():
            ranks = [tuple(map(int, t.split("/"))) for t in p["purchases"].split()]
            self.assertEqual(len(ranks), len(dict(ranks)))
            self.assertEqual(sum(dict(ranks).values()), int(p["budget"]), name)
            self.assertEqual(len(p["gear"].split()), 20)

    def test_first_clear_inputs(self):
        for name, p in self.plans.items():
            if not name.startswith("pre"):
                continue
            other = self.plans[name[3:]]
            self.assertIn("+963228", other["gear"])
            self.assertEqual(p["gear"], other["gear"].replace("+963228", "+963221"))
            for key in ("pace", "limit", "classes", "purchases", "options", "prep"):
                self.assertEqual(p[key], other[key])

    def test_progression(self):
        for label, expected in {"preseven": (23, 20), "prebrain": (30, 29),
                                "prewrist": (30, 30), "preceiling": (30, 30)}.items():
            for pace, wins in zip(("800", "1200"), expected):
                group = self.groups[label + pace]
                self.assertEqual(sum(r["outcome"] == "npc_death" for r in group), wins)
                self.assertEqual({r["classes"] for r in group}, {"1/2/7"})
                self.assertEqual({r["aa"] for r in group}, {"3402"})

    def test_comparable_inputs(self):
        for pace in ("800", "1200"):
            for source, change in (("pal", "bless"), ("knight", "guard"),
                                   ("bard", "duet"), ("ranger", "thorns")):
                original, variant = self.plans[source + pace], self.plans[change + pace]
                for field in ("budget", "pace", "limit", "gear", "classes"):
                    self.assertEqual(original[field], variant[field])
                if source == "knight":
                    self.assertEqual(original["purchases"], variant["purchases"])
                    self.assertEqual((original["opener"], variant["opener"]), ("100", "75"))

    def test_duet(self):
        self.assertEqual({k for k, v in self.plans.items() if v["duet23"] == "1"},
                         {"duet800", "duet1200"})
        for label, expected in (("bard", 0), ("duet", 50)):
            self.assertEqual(sum(int(i["psalm"]) for i in self.rows
                                 if i["plan"].startswith(label)), expected)

    def test_healing(self):
        for r in self.rows:
            self.assertLessEqual(int(r["tap_restored"]), int(r["tap_requested"]))
            if r["plan"].startswith("pal8") or r["plan"].startswith("pal1"):
                self.assertEqual(int(r["blessings"]), 0)
        procs = [r for r in self.rows if r["plan"].startswith("bless")]
        self.assertEqual(sum(int(i["blessings"]) for i in procs), 391)
        self.assertEqual(sum(int(i["blessing_hp"]) for i in procs), 230860)


if __name__ == "__main__":
    unittest.main()
