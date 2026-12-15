"""Offline validation of the isolated paced combat capture. Run from any directory."""
import unittest

from paired import DRAGONS, group_trials, read, score


def summarize(rows):
    plans = group_trials(rows)
    for row in score(rows):
        series = plans[row["plan"]]

        def total(field):
            return sum(int(x[field]) for x in series)

        def ratio(field, divisor):
            return round(total(field) / divisor, 3) if divisor else ""

        seconds = sum(float(x["seconds"]) for x in series)
        cost = total("nuke_cost")
        row.update(pace=series[0]["pace"], mr_before=series[0]["mr_before"], mr_buff=series[0]["mr_buff"],
                   haste=series[0]["haste"],
                   dps=ratio("total", seconds), incoming_dps=ratio("incoming", seconds),
                   inputs_sec=ratio("inputs", seconds), disc_starts=total("discs"),
                   rejected_heals=total("failed_heals"), mana_paid=total("paid"),
                   direct_spell=series[0]["nuke"], direct_cost=cost,
                   direct_damage=total("nuke_damage"), direct_dpm=ratio("nuke_damage", cost),
                   restored=total("tap_restored"), tap_hpm=ratio("tap_restored", cost),
                   bane_cost=total("bane_cost"), bane_damage=total("bane"),
                   bane_dpm=ratio("bane", total("bane_cost")), canni_starts=total("canni"),
                   pet_dps=ratio("pet", seconds))
        yield row


class PacedTrials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = read("paced-trials.csv")
        cls.plans = group_trials(cls.raw)

    def test_rebuild(self):
        self.assertEqual(len(self.plans), 143)
        self.assertEqual(len(self.raw), 4290)
        self.assertEqual([{k: str(v) for k, v in row.items()} for row in summarize(self.raw)],
                         read("paced-summary.csv"))

    def test_classes_and_resists(self):
        self.assertEqual({int(x) for r in self.raw for x in r["classes"].split("/")}, set(range(1, 17)))
        for base in ("worn", "pre", "crown"):
            for suffix in ("jewels", "jewelsmr", "resist", "resistfull"):
                for r in self.plans[base + suffix]:
                    self.assertGreater(int(r["mr_before"]), int(self.plans[base][0]["mr_before"]))
                    self.assertEqual(int(r["mr_buff"]), int(suffix != "jewels"))
                    self.assertEqual(r["aa"], "3402")

    def test_matched_mr_casts(self):
        for base in ("worn", "pre", "crown"):
            for low, high in (("jewels", "jewelsmr"), ("four", "resist"), ("fourhp", "resistfull"),
                              ("stock", "stockmr")):
                left, right = (self.plans[base + suffix] for suffix in (low, high))
                for key in ("aa", "mr_before", "pull_hp", "ac", "mana_start", "main", "haste"):
                    self.assertEqual({r[key] for r in left}, {r[key] for r in right})
                self.assertTrue(all(r["mr_buff"] == "0" for r in left))
                self.assertTrue(all(r["mr_buff"] == "1" for r in right))
        self.assertEqual({r["nuke_cost"] for r in self.plans["noice"]}, {"0"})

    def test_shared_input_window(self):
        for r in self.raw:
            ms = int(r["pace"])
            self.assertIn(ms, (500, 800, 1200))
            self.assertGreaterEqual(int(r["min_gap"]), ms)
            self.assertLessEqual(int(r["inputs"]) * ms, round(float(r["seconds"]) * 1000))
            self.assertLessEqual(int(r["buttons"]) + int(r["mends"]), int(r["inputs"]))

    def test_matching_gear_and_aa(self):
        for name in ("worn", "pre", "crown", "monk", "roguequick", "zerkhold", "magecare",
                     "bstcare", "tap", "nobane"):
            for suffix in ("500", "1200", "aware"):
                for key in ("aa", "hp", "ac", "main", "haste", "mana_start", "heal", "sd"):
                    self.assertEqual(self.plans[name][0][key], self.plans[name + suffix][0][key])
        for r in self.raw:
            if r["main"] == "611050":
                self.assertEqual((r["damage"], r["delay"], r["shield"]), ("30", "30", "1"))
            if r["main"] == "605606":
                self.assertEqual(r["shield"], "0")

    def test_active_control(self):
        rows = [r for r in self.raw if r["runner"] == "aware10" and r["boss"] == "108511"]
        self.assertTrue(any(int(r["silence_measured"]) for r in rows))
        self.assertTrue(any(int(r["failed_heals"]) for r in self.plans["worn"]
                            if r["boss"] == "108511"))
        self.assertTrue(any(int(r["discs"]) for r in self.plans["wornguard"]))

    def test_direct_meter(self):
        for name, spell in (("soul", "447"), ("night", "1618"), ("deflux", "1613"), ("spirit", "525")):
            series = self.plans[name]
            self.assertEqual({r["nuke"] for r in series}, {spell})
            self.assertEqual({r["runner"] for r in series}, {"meter10"})
            for key in ("nuke_cost", "taps", "tap_restored"):
                self.assertGreater(sum(int(r[key]) for r in series), 0)
        for r in self.raw:
            self.assertLessEqual(int(r["tap_restored"]), min(int(r["tap_missing"]), int(r["tap_requested"])))
            self.assertLessEqual(int(r["nuke_cost"]) + int(r["bane_cost"]), int(r["paid"]))

    def test_shaman_controls(self):
        for name in ("nobane", "neither"):
            self.assertFalse(any(int(x["bane_cost"]) or int(x["bane"]) for x in self.plans[name]))
        for name in ("nocan", "neither"):
            self.assertFalse(any(int(x["canni"]) for x in self.plans[name]))

    def test_raid_tiers(self):
        rows = read("paced-rewards.csv")
        items = {(r["boss"], int(r["id"])): r for r in rows}
        self.assertEqual(set(DRAGONS), {r["boss"] for r in rows})
        self.assertEqual(len(items), 52 * 4)
        base = [(boss, i) for boss, i in items if i < 200000]
        self.assertEqual(len(set(i for _, i in base)), 51)
        for boss, i in base:
            previous = items[boss, i]
            for tier in (1, 2, 3):
                current = items[boss, i + tier * 200000]
                self.assertGreaterEqual(int(current["haste"]), int(previous["haste"]))
                for key in ("worneffect", "focuseffect", *("augslot%dtype" % j for j in range(1, 7))):
                    if int(previous[key]) > 0:
                        self.assertGreater(int(current[key]), 0)
                previous = current


if __name__ == "__main__":
    unittest.main()
