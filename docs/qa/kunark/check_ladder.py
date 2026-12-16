"""Reproduce scoring and check candidate scope and accepted rank costs."""
import unittest
from collections import Counter
import ladder
import paired
import check_obtainable


def scores(rows):
    plans = paired.group_trials(rows)
    for item in check_obtainable.scores(rows):
        group = plans[item["plan"]]

        def total(field):
            return sum(int(r[field]) for r in group)

        seconds = sum(float(r["seconds"]) for r in group)
        item.update(weaken=group[0]["weaken"], resisted=total("weak_resist"),
                    landed=total("weak_delivery"), cost=total("weak_cost"),
                    direct_resists=total("direct_resist"), direct_delivered=total("direct_delivery"),
                    special_requests=total("melee_requests"), pet_heals=total("care"),
                    canni=total("canni"), mana_start=group[0]["mana_start"],
                    net_dps=round(sum(int(r["hp_start"]) - (0 if r["outcome"] == "npc_death"
                                  else int(r["hp_left"])) for r in group) / seconds, 2))
        yield item


class Ladder(unittest.TestCase):
    def test_classic_bridge(self):
        clean = ladder.fresh_snapshot()
        stock = ladder.snapshot()
        target = ladder.candidate(stock)
        self.assertEqual(sum(clean[i] != stock[i] for i in stock), 237)
        self.assertEqual(sum(clean[i] != target[i] for i in stock), 323)
        for i, row in clean.items():
            for key in ladder.FIELDS:
                self.assertGreaterEqual(target[i][key], row[key])
        for reverse in (True, False):
            sql = ladder.sql(reverse, fresh_classic=True)
            self.assertIn("@ok=323", sql)
            self.assertIn("NOT EXISTS(SELECT 1 FROM character_data)", sql)

    def test_scope(self):
        old = ladder.snapshot()
        new = ladder.candidate(old)
        self.assertEqual(len(old), 324)
        self.assertEqual([i for i in old if new[i] == old[i]], [14709])
        for i, r in old.items():
            tier, base = divmod(i, 200000)
            for key, value in new[i].items():
                if r[key] == value:
                    continue
                self.assertGreater(value, r[key])
                self.assertEqual(value % 5, 0)
                if key in ladder.FIELDS[:5]:
                    self.assertLess(tier, 2)
                    self.assertNotIn(base, ladder.JEWELS)
                    self.assertLessEqual(value, old[i + 200000][key])
                else:
                    self.assertIn(key, ladder.FIELDS[5:])
                    self.assertLessEqual(value, 20)
        with self.assertRaises(ValueError):
            ladder.candidate({**old, 1: old[4515]})
        for reverse in (True, False):
            text = ladder.sql(reverse)
            self.assertIn("@ok=323", text)
            self.assertEqual(text.count("UPDATE items"), 1)
            self.assertIn("FOR UPDATE", text)

    def test_order(self):
        needs = {637: [(92, 3)], 1213: [(637, 1)]}
        chain = {92: 93, 93: 94}
        self.assertEqual(ladder.prioritize([1213, 637, 94, 93, 92], chain, needs),
                         [92, 93, 94, 637, 1213])
        self.assertEqual(ladder.prioritize([637], chain, needs), [637])
        with self.assertRaises(ValueError):
            ladder.prioritize([92, 93], {92: 93, 93: 92}, {})

    def test_trials(self):
        rows = paired.read("ladder-trials.csv")
        plans = paired.group_trials(rows)
        self.assertEqual(len(rows), 3540)
        self.assertEqual(paired.read("ladder-summary.csv"),
                         [{k: str(v) for k, v in r.items()} for r in scores(rows)])
        manifest = {r["plan"]: r for r in paired.read("ladder-plans.csv")}
        self.assertEqual(plans.keys(), manifest.keys())
        for k, series in plans.items():
            m = manifest[k]
            check_obtainable.validate_spells(list(map(int, m["classes"].split("/"))),
                                             list(map(int, m["spells"].split())))
            ranks = [tuple(map(int, p.split("/"))) for p in m["rank_costs"].split()]
            self.assertEqual(len(ranks), len(set(i for i, _ in ranks)))
            self.assertLessEqual(int(series[0]["aa"]), int(m["budget"]))
            self.assertEqual(sum(cost for _, cost in ranks), int(series[0]["aa"]))
            if "final" in k or "steady" in k:
                self.assertTrue({637, 1213, 1050}.issubset(i for i, _ in ranks))
            for r in series:
                self.assertIn(r["pace"], ("800", "1200"))
                self.assertGreaterEqual(int(r["min_gap"]), int(r["pace"]))
                self.assertEqual(m["classes"], r["classes"])
        self.assertEqual(Counter(r["pace"] for r in rows if "steady" in r["plan"] or r["plan"].startswith("palfinal")),
                         {"800": 240, "1200": 240})


if __name__ == "__main__":
    unittest.main()
