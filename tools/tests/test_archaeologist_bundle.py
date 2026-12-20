"""Cross-check the runtime that the staging command actually ships."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kunark_archaeologist as ka


class Bundle(unittest.TestCase):
    def setUp(self):
        self.book, self.items, self.world = ka.load()

    def test_reproducible_and_exclusive(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "release"
            actual = ka.build(path)
            self.assertEqual(actual, ka.build(Path(tmp) / "second"))
            self.assertEqual(actual, json.loads((path / "manifest.json").read_bytes()))
            self.assertRaises(FileExistsError, ka.build, path)
            self.assertEqual(len(list((path / "quests").glob("*/*.pl"))), 20)
            self.assertEqual(len(list((path / "plugins").glob("*.pl"))), 2)
            self.assertEqual(actual["rows"]["tradeskill_recipe_entries"], 22)
            self.assertEqual(actual["rows"]["lootdrop"], 82)
            self.assertEqual(actual["rows"]["items"], 72)

    def test_shared_journal_has_a_single_unambiguous_exchange(self):
        sites = ka.scripts(self.book, self.items, self.world)
        trades = [s for v in sites.values() for s in v["steps"]]
        self.assertEqual(len(trades), 41)
        self.assertEqual({s["final"] for s in trades if s["final"]}, {q["id"] for q in self.book["quests"]})
        self.assertEqual(len({s["give"]["id"] for s in trades if s["final"]}), 10)
        journal = [s for s in trades if s["give"]["name"] == "Torn Journal"]
        self.assertEqual(len(journal), 1)
        self.assertIn("Kaelana", " ".join(journal[0]["next"]))
        self.assertIn("Kuughrak", " ".join(journal[0]["next"]))
        self.assertEqual(sites[995705]["offer"]["id"], self.items["Note to Dajrool"]["id"])

    def test_refuse_unreachable_routes(self):
        self.world["drops"].pop("Goblin Canine")
        with self.assertRaisesRegex(ValueError, "Goblin Canine"):
            ka.validate(self.book, self.items, self.world)

    def test_refuse_ambiguous_handin(self):
        self.book["quests"][-1]["steps"][0]["give"] = "Blood Runed Staff"
        self.assertRaises(ValueError, ka.scripts, self.book, self.items, self.world)

    def test_no_override_of_stock_and_scoped_rollback(self):
        scopes, checks, changes = ka.plan(self.book, self.items, self.world)
        self.assertTrue(all(s.startswith("INSERT INTO ") for s in changes))
        self.assertTrue(any("loot owners" in s for s in checks))
        self.assertTrue(any("missing stock source" in s for s in checks))
        rollback = ka.migration("rollback", "test", scopes, checks, changes)
        self.assertIn("history present", rollback)
        for table, (where, _) in scopes.items():
            self.assertIn("DELETE FROM " + ka.col(table) + " WHERE " + where + ";", rollback)
            self.assertIn("drift " + table, rollback)
        self.assertNotIn("DELETE FROM player_titlesets", rollback)
        self.assertNotIn("DELETE FROM nightcap_archaeology ", rollback)


if __name__ == "__main__":
    unittest.main()
