"""Verify native paired sustain trials against the private windows study."""
import unittest

import paired
import roles


EXTENDED = {label+pace for label in ("long", "rescue", "light", "save", "late", "silence")
            for pace in ("800", "1200")}


def rollup(rows):
    for name in sorted({r["plan"] for r in rows}):
        group = [r for r in rows if r["plan"] == name]

        def total(key):
            return sum(int(i[key]) for i in group)

        seconds = sum(float(i["seconds"]) for i in group)
        wins = [r for r in group if r["outcome"] == "npc_death"]
        yield dict(plan=name, trials=len(group), wins=len(wins),
                   **{label: sum(i["boss"] == b for i in wins)
                      for b, label in paired.DRAGONS.items()},
                   deaths=sum(i["outcome"] == "player_death" for i in group),
                   timeouts=sum(i["outcome"] == "timeout" for i in group),
                   mean_seconds=round(seconds/len(group), 2),
                   dps=round(total("total")/seconds, 2),
                   low_mana=total("end_low"), fort_ends=total("fort_ends"),
                   recovery=total("fort_recovered"), hand_hp=total("loh_hp"),
                   tap_requested=total("tap_requested"), tap_hp=total("tap_restored"),
                   tap_pct=round(100*total("tap_restored")/total("tap_requested"), 2)
                   if total("tap_requested") else "",
                   hp_per_mana=round(total("tap_restored")/total("nuke_cost"), 2)
                   if total("nuke_cost") else "")


class Recovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = paired.read("recovery-trials.csv")
        cls.groups = paired.group_trials(cls.rows, extended=EXTENDED)
        cls.plans = {p["plan"]: p for p in paired.read("recovery-plans.csv")}
        cls.previous = {p["plan"]: p for p in paired.read("windows-plans.csv")}
        cls.ref = {(r["plan"], r["boss"], r["seed"]): r for r in paired.read("windows-trials.csv")}

    def test_matrix(self):
        self.assertEqual(len(self.rows), 720)
        self.assertEqual(len(self.plans), 24)
        self.assertEqual(self.plans.keys(), self.groups.keys())
        self.assertEqual(paired.read("recovery-summary.csv"),
                         [{k: str(v) for k, v in i.items()}
                          for i in roles.summarize(self.rows, extended=EXTENDED)])
        for r in self.rows:
            p = self.plans[r["plan"]]
            self.assertEqual(r["classes"], p["classes"])
            self.assertFalse(r["missing"])
            self.assertEqual(r["pace"], p["pace"])
            self.assertGreaterEqual(int(r["min_gap"]), int(r["pace"]))
            self.assertEqual(r["limit"], "1800" if r["plan"] in EXTENDED else "900")

    def test_control_inputs(self):
        for name, plan in self.plans.items():
            previous = self.previous[plan["control"]]
            for field in ("gear", "budget", "purchases", "prep", "reserve", "classes", "limit", "pace"):
                self.assertEqual(plan[field], previous[field], (name, field))
            ranks = [tuple(map(int, token.split("/"))) for token in plan["purchases"].split()]
            self.assertEqual(len(ranks), len(dict(ranks)))
            self.assertEqual(sum(dict(ranks).values()), int(plan["budget"]))
            self.assertEqual({r["aa"] for r in self.groups[name]}, {plan["budget"]})

    def test_replays(self):
        for r in self.rows:
            k = r["plan"]
            if not (k.startswith(("long", "tap", "pal")) or
                    k.startswith("silence") and r["boss"] != "108511" or
                    k.startswith("light") and r["boss"] not in ("108511", "108513") or
                    k.startswith("late") and r["boss"] in ("108511", "108513")):
                continue
            ref = self.ref[self.plans[k]["control"], r["boss"], r["seed"]]
            # Prior 447 parser had no native missing-HP field.
            fields = ref.keys() - {"plan", "runner", "tap_missing"}
            self.assertEqual({f: r[f] for f in fields}, {f: ref[f] for f in fields}, k)

    def test_tap(self):
        for pace in ("800", "1200"):
            for label, hp in (("tap", "101"), ("gate95", "95"), ("gate85", "85")):
                self.assertEqual(self.plans[label+pace]["tap_hp"], hp)
                for r in self.groups[label+pace]:
                    self.assertLessEqual(int(r["tap_restored"]), int(r["tap_requested"]))
                    self.assertLessEqual(int(r["tap_restored"]), int(r["tap_missing"]))
                    self.assertLessEqual(int(r["tap_full"]), int(r["tap_zero"]))
                    self.assertLessEqual(int(r["tap_zero"]), int(r["taps"]))

    def test_new_seeds(self):
        rows = paired.read("recovery-repeat-trials.csv")
        plans = paired.read("recovery-repeat-plans.csv")
        self.assertEqual(len(plans), 16)
        self.assertEqual(len(rows), 480)
        keys = set()
        for p in plans:
            self.assertEqual(self.plans[p["plan"]], p)
            for boss in paired.DRAGONS:
                for seed in range(16, 21):
                    keys.add((p["plan"], boss, str(seed)))
        for r in rows:
            keys.remove((r["plan"], r["boss"], r["seed"]))
            p = self.plans[r["plan"]]
            self.assertEqual((r["aa"], r["pace"], r["classes"], r["limit"]),
                             (p["budget"], p["pace"], p["classes"], p["limit"]))
            self.assertFalse(r["missing"])
            self.assertGreaterEqual(int(r["min_gap"]), int(r["pace"]))
            self.assertTrue(0 < float(r["seconds"]) <= int(r["limit"]))
            self.assertIn(r["outcome"], ("player_death", "npc_death", "timeout"))
            if r["outcome"] == "timeout":
                self.assertEqual(float(r["seconds"]), int(r["limit"]))
            self.assertLessEqual(int(r["tap_restored"]), int(r["tap_requested"]))
        self.assertFalse(keys)

    def test_all_seeds(self):
        rows = self.rows + paired.read("recovery-repeat-trials.csv")
        self.assertEqual(paired.read("recovery-all.csv"),
                         [{k: str(v) for k, v in i.items()} for i in rollup(rows)])

    def test_defense(self):
        for pace in ("800", "1200"):
            self.assertEqual(self.plans["hand"+pace]["hand_hp"], "55")
            self.assertEqual(self.plans["nimble"+pace]["opener"], "75")
            self.assertEqual(self.plans["light"+pace]["light_floor"], "3000")
        for r in self.rows:
            self.assertLessEqual(int(r["loh_start"]), int(r["loh_attempt"]))
            self.assertLessEqual(int(r["loh_attempt"]), 1)
            self.assertLessEqual(int(r["fort_recovered"]), int(r["fort_ends"]))
            self.assertLessEqual(int(r["post_ms"]), 10000*int(r["fort_ends"]))


if __name__ == "__main__":
    unittest.main()
