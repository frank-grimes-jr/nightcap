"""Offline checks and scoring for the acquisition-controlled VP trials."""
import csv
from pathlib import Path
import re
import unittest

import paired
import vambraces


ROOT = Path(__file__).resolve().parents[3]
CLASSES = "WAR CLR PAL RNG SHD DRU MNK BRD ROG SHM NEC WIZ MAG ENC BST BER".split()
LEVELS = {
    int(i): list(map(int, s.split(",")))
    for i, s in re.findall(r"\{(\d+), \{([\d,]+)\}\}",
                            (ROOT / "server-mods/code/common/spell_class_catalog.h").read_text())
}
with (ROOT / "config/kunark-classes.csv").open(encoding="utf-8-sig") as stream:
    ROUTES = {(r["class"], int(r["id"])): r for r in csv.DictReader(stream)}


def validate_spells(classes, spells):
    """Run before native preparation. The widened DB class columns alone over-admit."""
    for spell in spells:
        for cls in classes:
            level = LEVELS.get(spell, [255] * 16)[cls - 1]
            route = ROUTES.get((CLASSES[cls - 1], spell), {})
            if 1 <= level <= 50 or (route.get("decision") in ("allow", "continuity")
                                    and 0 < int(route["level"]) <= 60):
                break
        else:
            raise ValueError(f"Unavailable level 60 spell {spell} for {classes}")


def scores(rows):
    plans = paired.group_trials(rows)
    for result in paired.score(rows):
        group = plans[result["plan"]]
        first = group[0]

        def total(k):
            return sum(int(r[k]) for r in group)

        def ratio(k, d):
            return round(total(k) / d, 3) if d else ""

        seconds = sum(float(x["seconds"]) for x in group)
        result.update({k: first[k] for k in ("classes", "pace", "hp", "ac", "sd", "heal", "mr", "fr",
                                             "cr", "pr", "dr", "nuke", "dot")})
        result.update(dps=ratio("total", seconds), pet_dps=ratio("pet", seconds),
                      skill_dps=ratio("stab", seconds), direct_dpm=ratio("nuke_damage", total("nuke_cost")),
                      dot_dpm=ratio("dot_damage", total("dot_cost")),
                      dot_resisted=total("dot_resist"), dot_landed=total("dot_landed"),
                      dot_complete=total("complete"), dot_damage=total("dot_damage"),
                      dot_spent=total("dot_cost"), breath_resisted=total("breath_resist"),
                      breath_delivered=total("breath_delivery"), healing_spent=total("heal_cost"),
                      out_of_mana=sum(int(r["mana"]) < 200 for r in group))
        yield result


class Acquisition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = paired.read("obtainable-trials.csv")
        cls.plans = paired.group_trials(cls.rows)
        cls.manifest = {r["plan"]: r for r in paired.read("obtainable-plans.csv")}

    def test_counts(self):
        self.assertEqual(len(self.plans), 159)
        self.assertEqual(len(self.rows), 4770)
        self.assertEqual(self.plans.keys(), self.manifest.keys())
        self.assertEqual(paired.read("obtainable-summary.csv"),
                         [{k: str(v) for k, v in r.items()} for r in scores(self.rows)])

    def test_catalog(self):
        for row in self.manifest.values():
            validate_spells(list(map(int, row["classes"].split("/"))),
                            list(map(int, row["spells"].split())))
        for classes, spell in [([1, 2, 14], 1698), ([3, 1, 7], 60),
                               ([3, 1, 7], 61), ([3, 1, 7], 62)]:
            with self.assertRaises(ValueError):
                validate_spells(classes, [spell])

    def test_native(self):
        for r in self.rows:
            self.assertFalse(r["missing"])
            self.assertIn(int(r["pace"]), (800, 1200))
            self.assertGreaterEqual(int(r["min_gap"]), int(r["pace"]))
            self.assertLessEqual(int(r["complete"]), int(r["dot_landed"]))
            self.assertLessEqual(int(r["dot_landed"]), int(r["dot_delivery"]))
            self.assertLessEqual(int(r["aa"]), int(self.manifest[r["plan"]]["budget"]))
            self.assertLessEqual(int(r["dot_cost"]), int(r["paid"]))
            if r["main"] == "611050":
                self.assertEqual((r["damage"], r["delay"], r["shield"]), ("30", "30", "1"))

    def test_sources(self):
        sources = {int(r["base"]) for r in paired.read("obtainable-sources.csv")}
        for plan in self.manifest.values():
            equipment = list(map(int, plan["gear"].split()))
            self.assertEqual(len(equipment), 20)
            for i in equipment:
                self.assertTrue(i == 0 or i % 200000 in sources)
        self.assertNotIn(68251, sources)
        self.assertNotIn(2630, sources)

    def test_durations(self):
        episodes = paired.read("obtainable-durations.csv")
        self.assertEqual({r["plan"] for r in episodes},
                         set("retry sh32 sh436 dr1601 dr1600 dr665 tap ne1615 ne1617".split()))
        for name in {r["plan"] for r in episodes}:
            for fight in self.plans[name]:
                matching = [r for r in episodes if r["plan"] == name
                            and r["seed"] == fight["seed"] and r["boss"] == fight["boss"]]
                self.assertEqual(len(matching), int(fight["dot_landed"]))
                self.assertEqual(sum(int(r["completed"]) for r in matching), int(fight["complete"]))
                self.assertLessEqual(sum(int(r["damage"]) for r in matching), int(fight["dot_damage"]))

    def test_resistance_pairs(self):
        for name in ("clear", "fire", "cold", "poison", "disease", "magic", "all"):
            plan = "cleric" + name
            self.assertEqual(self.manifest[plan]["gear"], self.manifest["clericclear"]["gear"])
            self.assertEqual(self.plans[plan][0]["aa"], self.plans["clericclear"][0]["aa"])
        for key, label in zip(("fr", "cr", "pr", "dr", "mr"), ("fire", "cold", "poison", "disease", "magic")):
            self.assertGreater(int(self.plans["cleric" + label][0][key]),
                               int(self.plans["clericclear"][0][key]))

    def test_classification(self):
        for rollback in (True, False):
            text = vambraces.sql(rollback)
            self.assertIn("@matched_vambraces = 4", text)
            self.assertIn("4566, 204566, 404566, 604566", text)
            self.assertIn("SET itemtype = " + ("11" if rollback else "10"), text)
        for r in self.plans["socketarms"]:
            self.assertEqual((r["armtype"], r["magic"]), ("10", "1"))
        self.assertTrue(all(r["magic"] == "0" for r in self.plans["socketlegs"]))


if __name__ == "__main__":
    unittest.main()
