"""Kunark Archaeologist world contract. No database or client required."""

import itertools
import json
import math
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "kunark-archaeologist"


def read(name):
    return json.loads((CONFIG / f"{name}.json").read_text(encoding="utf-8"))


class ArchaeologistWorld(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        world = read("world")
        cls.npcs = world["npcs"]
        cls.drops = world["drops"]
        cls.items = read("items")
        definitions = read("quests")
        cls.quests = definitions["quests"]
        cls.recipes = definitions["recipes"]

    def test_every_contact_has_one_home(self):
        self.assertEqual(sorted(n["id"] for n in self.npcs), list(range(995700, 995750)))
        self.assertEqual(len({n["name"].casefold() for n in self.npcs}), len(self.npcs))
        self.assertEqual(Counter(n["role"] for n in self.npcs), {"quest": 20, "enemy": 30})
        contacts = [n for n in self.npcs if n["role"] == "quest"]
        starters = []
        used = set()
        for quest in self.quests:
            for key in [quest["start"], *(step["npc"] for step in quest["steps"])]:
                found = [n for n in contacts if n["name"].startswith(key)]
                self.assertEqual(len(found), 1, key)
                used.add(found[0]["id"])
            starters.append(next(n["zone"] for n in contacts if n["name"].startswith(quest["start"])))
        self.assertEqual(used, set(range(995700, 995720)))
        self.assertEqual(Counter(starters), {"cabeast": 3, "firiona": 4, "overthere": 3})
        self.assertEqual(next(n["name"] for n in contacts if n["id"] == 995715), "Auralines_Echo")

    def test_every_hunt_has_a_source_and_no_quest_skip(self):
        steps = [s for q in self.quests for s in q["steps"]] + self.recipes
        generated = {s["give"] for s in steps} | {q.get("offer") for q in self.quests}
        required = {item for s in steps for item in s["take"]} - generated
        self.assertEqual(set(self.drops), required)
        self.assertEqual(len(required), 67)
        self.assertFalse(required - self.items.keys())
        self.assertNotIn("Intricate Shield", required)
        self.assertEqual([s["npc"] for s in self.drops["Sphere of Primal Elements"]], [89143])
        self.assertTrue(self.drops["Sphere of Primal Elements"][0]["existing"])
        # Some Nurga goblins share both template and loot table with Droga.
        # Only these two ordinary goblins are exclusive to the Mines. The
        # named miners supplement them with a targeted page or extra teeth.
        for item in ["Goblin Canine", *(f"Elyrian's Journal Pg. {p}" for p in (15, 17, 18, 22))]:
            sources = self.drops[item]
            self.assertEqual({s["npc"] for s in sources if "owners" in s}, {107162, 107169})
            self.assertEqual({s["zone"] for s in sources}, {"nurga"})
            self.assertTrue(any("owners" not in s for s in sources))

    def test_dedicated_loot_and_stock_table_scopes(self):
        enemies = {n["id"]: n for n in self.npcs if n["role"] == "enemy"}
        tables, used = {}, set()
        for name, sources in self.drops.items():
            self.assertTrue(sources, name)
            seen = set()
            for source in sources:
                npc = source["npc"]
                table = source.get("loottable_id")
                self.assertNotIn(table or npc, seen, name)
                seen.add(table or npc)
                self.assertTrue(0 < source["chance"] <= 100)
                if table is None:
                    self.assertIn(npc, enemies)
                    for key in ("name", "zone"):
                        self.assertEqual(source[key], enemies[npc][key])
                    self.assertNotIn("existing", source)
                    used.add(npc)
                else:
                    self.assertGreater(table, 0)
                    self.assertIn(npc, source["owners"])
                    self.assertEqual(source["owners"], sorted(set(source["owners"])))
                    scope = source["zone"], source["name"], source["owners"]
                    self.assertEqual(tables.setdefault(table, scope), scope)
                    if source.get("existing"):
                        self.assertEqual(set(self.items[name]), {"id"})
                if not source.get("existing"):
                    # Even one pool can get four independent rolls in Nightcap.
                    self.assertLessEqual(source["chance"], 55)
        self.assertEqual(used, set(enemies))
        self.assertNotIn(100, tables)  # shared by several unrelated elemental templates

    def test_reviewed_spawn_clearances(self):
        for npc in self.npcs:
            self.assertGreater(npc["template"], 0)
            self.assertGreater(npc["anchor"], 0)
            self.assertTrue(0 <= npc["heading"] < 512)
            self.assertTrue(all(math.isfinite(npc[c]) for c in "xyz"))
            self.assertNotIn("loottable_id", npc["fields"])
            geometry = npc["geometry"]
            self.assertTrue(1 < npc["z"] - geometry["ground"] < 6)
            self.assertGreaterEqual(geometry["clearance"], 10)
            self.assertLessEqual(geometry["spread"], 1)
            self.assertGreaterEqual(geometry["nearest"], 10)
            self.assertGreaterEqual(npc["respawntime"], 1200 if npc["role"] == "enemy" else 300)
        for a, b in itertools.combinations(self.npcs, 2):
            if a["zone"] == b["zone"]:
                self.assertGreater(math.dist([a[c] for c in "xyz"], [b[c] for c in "xyz"]), 10)

    def test_public_hole_homes_are_additive(self):
        hole = {n["name"]: n for n in self.npcs if n["zone"] == "hole"}
        self.assertEqual(set(hole), {"The_Stone_Caller", "Lamenting_Spirit"})
        points = (ROOT / "docs/quests/kunark-hole/points.tsv").read_text(encoding="utf-8-sig")
        anchors = {int(line.split("\t", 1)[0]) for line in points.splitlines()[1:] if line}
        for n in hole.values():
            self.assertIn(n["anchor"], anchors)
            self.assertNotIn(n["id"], anchors)


if __name__ == "__main__":
    unittest.main()
