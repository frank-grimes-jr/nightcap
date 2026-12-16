"""Offline checks for the private matched VP trials."""
import unittest
import statistics
from collections import Counter
import check_obtainable
import paired
import matched


def summarize(rows, *, extended=()):
    plans = paired.group_trials(rows, extended=extended)
    for score in paired.score(rows, extended=extended):
        group = plans[score["plan"]]
        for boss in ["all", *paired.DRAGONS]:
            series = [r for r in group if boss == "all" or r["boss"] == boss]

            def total(key):
                return sum(float(r[key]) for r in series)

            def pct(key):
                return round(100 * total(key) / total("samples"), 2)

            def dps(key):
                return round(total(key) / total("seconds"), 2)

            net = sum(int(r["hp_start"]) - (0 if r["outcome"] == "npc_death"
                      else int(r["hp_left"])) for r in series)
            outcomes = Counter(r["outcome"] for r in series)
            yield dict(plan=score["plan"], boss=paired.DRAGONS.get(boss, boss),
                       aa=score["aa"], pace=series[0]["pace"], wins=outcomes["npc_death"],
                       deaths=outcomes["player_death"], timeouts=outcomes["timeout"],
                       seconds=round(statistics.median(float(r["seconds"]) for r in series), 2),
                       dps=dps("total"), net_dps=round(net / total("seconds"), 2),
                       pet=dps("pet"), skills=round(dps("monk") + dps("stab"), 2),
                       silence_pct=pct("silence_measured"), acid_pct=pct("acid_samples"),
                       acid_loss_pct=round(100 * total("acid_hp") / total("incoming"), 2),
                       healing_pct=pct("heal_samples"), low_hp_pct=pct("health_low"),
                       low_mana=sum(int(i["mana"]) < 200 for i in series))


class Matched(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = paired.read("matched-trials.csv")
        cls.groups = paired.group_trials(cls.rows)
        cls.manifest = {i["plan"]: i for i in paired.read("matched-plans.csv")}

    def test_coverage(self):
        self.assertEqual(len(self.rows), 4140)
        self.assertEqual(len(self.groups), 138)
        for name, group in self.groups.items():
            role = name.split("buff")[0].split("light")[0].split("combat")[0]
            if role == "necro":
                self.assertIn("1622", self.manifest[name]["prep"].split())
                self.assertTrue(all(r["pet_start"] == "1" for r in group))
            gear = self.manifest[name]["items"].split()
            self.assertEqual(len(gear), 20)
            self.assertEqual(sum(x.count("+") for x in gear), 5)
            for slot, item in matched.SLOTS.items():
                self.assertEqual(int(gear[slot - 1].split("+")[0]), item)

    def test_order_and_summon(self):
        names = {1: "Packrat", 2: "Other", 3: "Ferocity", 4: "Combat Stability"}
        self.assertEqual(matched.optimize([1, 2, 3, 4], names, {}, {}), [4, 3, 2, 1])
        e = {"preparation": {"spell_ids": [60, 63, 64, 1539, 20, 488]}}
        matched.configure("necro", e)
        self.assertEqual(e["preparation"]["spell_ids"][-3:], [1535, 359, 1622])
        self.assertEqual((e["pet6"], e["reagent6"]), (11, 13073))

    def test_matrix(self):
        self.assertEqual(self.groups.keys(), self.manifest.keys())
        self.assertEqual(paired.read("matched-summary.csv"),
                         [{k: str(v) for k, v in r.items()} for r in summarize(self.rows)])
        self.assertEqual(len({r["items"] for r in self.manifest.values()}), 1)
        for role in "pal monk beast druid magician mind necro shaman stab".split():
            for budget in [12, 18, 24]:
                for pace in [800, 1200]:
                    self.assertIn(f"{role}{budget}p{pace}", self.groups)

    def test_purchases_and_timing(self):
        for key, rows in self.groups.items():
            m = self.manifest[key]
            pairs = [tuple(map(int, s.split("/"))) for s in m["rank_costs"].split()]
            self.assertEqual(len(pairs), len(set(i for i, _ in pairs)))
            self.assertEqual(sum(cost for i, cost in pairs), int(rows[0]["aa"]))
            self.assertLessEqual(int(rows[0]["aa"]), int(m["budget"]))
            check_obtainable.validate_spells(list(map(int, m["classes"].split("/"))),
                                             list(map(int, m["spells"].split())))
            for r in rows:
                self.assertEqual(r["classes"], m["classes"])
                self.assertEqual(r["pace"], key.split("p")[-1])
                self.assertGreaterEqual(int(r["min_gap"]), int(r["pace"]))
                self.assertEqual(r["missing"], "")
                self.assertEqual((r["main"], r["damage"], r["delay"], r["shield"]),
                                 ("405740", "22", "27", "1"))

    def test_effects(self):
        for r in self.rows:
            if r["boss"] != "108513":
                self.assertEqual(int(r["acid_hp"]), 0)
            if r["boss"] != "108511":
                self.assertEqual(int(r["silence_hits"]), 0)
            self.assertLessEqual(int(r["silence_low"]), int(r["health_low"]))
            self.assertLessEqual(int(r["acid_hp"]), int(r["incoming"]))


if __name__ == "__main__":
    unittest.main()
