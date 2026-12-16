"""Isolated sequence tests. No server connection."""
import unittest
from unittest.mock import Mock

import cold_install
import combat
import continuity
import ladder


class ColdInstall(unittest.TestCase):
    host = "ab12cd34ef56"

    def test_order(self):
        script = dict(cold_install.stages(self.host))
        self.assertEqual(list(script), [
            "epics", "hold", "qa-gear", "qa-peak", "progression", "earned",
            "pacing", "combat", "continuity", "vambraces", "ladder", "pair"])
        self.assertEqual(script["combat"], combat.migration())
        self.assertEqual(script["continuity"], continuity.render(self.host, commit=True))
        self.assertEqual(script["ladder"], ladder.sql())
        self.assertNotEqual(script["ladder"], ladder.sql(fresh_classic=True))

    def test_unrecognized_host(self):
        db = Mock()
        with self.assertRaises(ValueError):
            list(cold_install.rehearse("shared", db))
        db.assert_not_called()

    def test_mismatch_blocks_saved_state_restore(self):
        calls = []

        def db(sql):
            self.assertIn("Cold private copy required", sql)
            self.assertIn("EXISTS(SELECT 1 FROM character_data)", sql)
            self.assertIn("EXISTS(SELECT 1 FROM inventory)", sql)
            calls.append(sql)
            return "4\t4" if len(calls) == 10 else "0\t0"

        with self.assertRaisesRegex(ValueError, "ladder"):
            list(cold_install.rehearse(self.host, db))
        self.assertEqual(len(calls), 11)

    def test_combat_contains_required_gear_and_encounters(self):
        rows = combat.records()
        self.assertEqual(sum(t == "items" for t, _, _ in rows), 366)
        self.assertEqual({n for t, n, _ in rows if t == "npc_types"},
                         {563, 564, 578, 579, 593, 594, 610, 611,
                          108509, 108510, 108511, 108512, 108513, 108517})


if __name__ == "__main__":
    unittest.main()
