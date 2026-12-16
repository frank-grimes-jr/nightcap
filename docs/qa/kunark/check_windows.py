"""Private native combat evidence, paired against timing.md."""
import unittest

import paired
import roles


EXTENDED = {"extend800", "extend1200"}


class Windows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = paired.read("windows-trials.csv")
        cls.groups = paired.group_trials(cls.rows, extended=EXTENDED)
        cls.plans = {p["plan"]: p for p in paired.read("windows-plans.csv")}
        cls.prior = {p["plan"]: p for p in paired.read("timing-plans.csv")}
        cls.ref = {(i["plan"], i["boss"], i["seed"]): i for i in paired.read("timing-trials.csv")}

    def test_scope(self):
        self.assertEqual(len(self.rows), 720)
        self.assertEqual(self.groups.keys(), self.plans.keys())
        self.assertEqual(paired.read("windows-summary.csv"),
                         [{k: str(v) for k, v in i.items()}
                          for i in roles.summarize(self.rows, extended=EXTENDED)])
        for i in self.rows:
            p = self.plans[i["plan"]]
            self.assertEqual(i["classes"], p["classes"])
            self.assertEqual(i["pace"], p["pace"])
            self.assertGreaterEqual(int(i["min_gap"]), int(p["pace"]))
            self.assertEqual(i["limit"], "1800" if i["plan"] in EXTENDED else "900")
            self.assertFalse(i["missing"])

    def test_purchases(self):
        for k, p in self.plans.items():
            prior = self.prior[p["control"]]
            self.assertEqual(p["gear"], prior["gear"])
            self.assertEqual(p["classes"], prior["classes"])
            ranks = [tuple(map(int, i.split("/"))) for i in p["purchases"].split()]
            self.assertEqual(len(ranks), len(dict(ranks)))
            expected = dict(tuple(map(int, i.split("/"))) for i in prior["purchases"].split())
            if k.startswith("pal"):
                expected.update(dict.fromkeys(range(7850, 7860), 0))
            self.assertEqual(dict(ranks), expected)
            self.assertEqual(sum(expected.values()), int(p["budget"]))
            self.assertEqual({int(i["aa"]) for i in self.groups[k]}, {sum(expected.values())})

    def test_control_replay(self):
        for i in self.rows:
            k = i["plan"]
            if not (k.startswith(("base", "skhigh", "paloff")) or
                    k.startswith("delay") and i["boss"] != "108511" or
                    k.startswith("early") and i["boss"] != "108513"):
                continue
            prev = self.ref[self.plans[k]["control"], i["boss"], i["seed"]]
            self.assertEqual({j: i[j] for j in prev}, dict(prev, plan=k, runner=i["runner"]))

    def test_extended(self):
        with self.assertRaises(ValueError):
            paired.group_trials(self.rows)
        count = 0
        for k in EXTENDED:
            for i in self.groups[k]:
                prev = self.ref[self.plans[k]["control"], i["boss"], i["seed"]]
                if prev["outcome"] == "timeout":
                    self.assertEqual(i["at900_hp"], prev["hp_left"])
                    self.assertEqual(i["at900_mana"], prev["mana"])
                    self.assertGreater(float(i["seconds"]), 900)
                    count += 1
                else:
                    self.assertEqual({j: i[j] for j in prev}, dict(prev, plan=k, runner=i["runner"]))
        self.assertEqual(count, 5)

    def test_tools(self):
        for speed in ("800", "1200"):
            def total(prefix, key):
                return sum(int(i[key]) for i in self.groups[prefix+speed])
            self.assertEqual(total("paloff", "loh_attempt"), 0)
            self.assertGreater(total("palon", "loh_hp"), 0)
            self.assertGreater(total("bard", "chant_samples"), 0)
            self.assertGreater(total("bard", "stab_checks"), 0)
            self.assertGreater(total("ranger", "thorn_samples"), 0)
            self.assertEqual(total("skhigh", "nuke_paid"), 0)
            self.assertGreater(total("sklow", "nuke_paid"), 0)
            self.assertGreater(total("tap", "tap_restored"), 0)
            self.assertLessEqual(total("tap", "tap_restored"), total("tap", "tap_requested"))


if __name__ == "__main__":
    unittest.main()
