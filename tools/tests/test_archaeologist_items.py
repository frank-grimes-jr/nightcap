"""Kunark Archaeologist equipment, stock identity and quest container checks."""

import json
import unittest
from pathlib import Path


CATALOG = Path(__file__).resolve().parents[2] / "config" / "kunark-archaeologist"


def read_unique(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f"Repeated item name or field: {name}")
        result[name] = value
    return result


class ArchaeologistItems(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = json.loads((CATALOG / "items.json").read_text(encoding="utf-8"),
                               object_pairs_hook=read_unique)
        cls.new = {name: row for name, row in cls.items.items() if "Name" in row}

    def test_stock_items_and_aliases(self):
        self.assertEqual(len(self.items), 114)
        self.assertEqual(len({row["id"] for row in self.items.values()}), len(self.items))
        self.assertEqual({row["id"] for row in self.new.values()}, set(range(910700, 910772)))
        for name in self.items.keys() - self.new.keys():
            self.assertEqual(set(self.items[name]), {"id"})
            self.assertLess(self.items[name]["id"], 200000)
        # Preserve the local names Fierfly Candle and The Dark Invocation in PEQ.
        self.assertEqual(self.items["Firefly Candle"], {"id": 6293})
        self.assertEqual(self.items["Dark Invocation"], {"id": 6542})
        self.assertEqual(self.items["Tome of the Corrupter"], {"id": 6573})
        self.assertEqual(self.items["Ivyshae Blade"], {"id": 6287})
        # Same names as unrelated stock loot. Neither is a valid substitute.
        self.assertNotEqual(self.items["Staff of Pain"]["id"], 36821)
        self.assertNotEqual(self.items["Ancient Blade"]["id"], 20670)

    def test_item_contract(self):
        for name, row in self.new.items():
            with self.subTest(name=name):
                self.assertEqual(name, row["Name"])
                self.assertLess(len(name.encode("ascii")), 64)
                self.assertRegex(row["idfile"], r"^IT[0-9]+$")
                self.assertIn(row["icon"], range(500, 7000))
                self.assertIn(row["size"], range(5))
                self.assertIn(row["weight"], range(128))
                self.assertEqual(row.get("stackable", 0), 0)
                self.assertEqual(row.get("stacksize", 1), 1)
                if row["questitemflag"]:
                    self.assertNotIn("augslot1type", row)
                    self.assertFalse({"proceffect", "clickeffect", "focuseffect"} & row.keys())
        # A single hand-in needs two separate teeth even on a LORE-enabled realm.
        self.assertEqual(self.items["Goblin Canine"]["loregroup"], 0)

    def test_quest_containers(self):
        bags = {name: row for name, row in self.new.items() if row.get("itemclass") == 1}
        self.assertEqual({name: row["bagslots"] for name, row in bags.items()}, {
            "Torn Journal": 4, "Shimmering Azure Box": 2, "Enchanted Box": 1,
            "Small Bone Box": 2, "Darksteel Chest": 3,
        })
        for name, row in bags.items():
            with self.subTest(name=name):
                self.assertEqual((row["bagtype"], row["bagsize"], row["bagwr"]), (30, 4, 0))
                self.assertFalse(row.get("slots"))

    def test_weapon_profiles(self):
        for name, expected in {
            # type, equip slots, class mask, race mask, damage, delay, proc, activation
            "War Staff of the Righteous": (3, 24576, 64, 1, 12, 23, 1812, 50),
            "Staff of Pain": (3, 24576, 64, 4096, 11, 21, 1812, 46),
            "Kuughrak's Blade": (0, 24576, 385, 17249, 12, 26, 446, 50),
            "Fanged Blade of Sirrik": (1, 8192, 17, 4096, 22, 35, 1801, 50),
        }.items():
            row = self.new[name]
            with self.subTest(name=name):
                self.assertEqual(tuple(row[key] for key in (
                    "itemtype", "slots", "classes", "races", "damage", "delay",
                    "proceffect", "proclevel2",
                )), expected)
                self.assertEqual((row["augslot1type"], row["augslot2type"]), (4, 20))

    def test_secondary_profiles(self):
        for name, expected in {
            # class mask, race mask, AC, click spell
            "Defender of the Faithful Heart": (550, 52447, 35, 1819),
            "Shield of the Dark": (530, 19233, 35, 1814),
            "Sacred Shield of Dread": (1536, 4096, 30, 447),
            "Shield of the Primal Mind": (14336, 18453, 25, 1815),
            "Arcane Orb of the Dark": (15360, 16421, 25, None),
        }.items():
            row = self.new[name]
            with self.subTest(name=name):
                self.assertEqual((row["classes"], row["races"], row["ac"],
                                  row.get("clickeffect")), expected)
                self.assertEqual((row["itemtype"], row["slots"]), (8, 16384))
                self.assertEqual((row["augslot1type"], row["augslot2type"]), (7, 20))
                if expected[-1] is None:
                    self.assertEqual((row["focuseffect"], row["focustype"]), (2338, 6))
                else:
                    self.assertEqual((row["clicktype"], row["clicklevel2"], row["casttime"],
                                      row["maxcharges"]), (5, 50, 13500, -1))

    def test_all_routes_resolve(self):
        routes = json.loads((CATALOG / "quests.json").read_text(encoding="utf-8"))
        references = set()
        for quest in routes["quests"]:
            for step in quest["steps"]:
                references.update(step["take"])
                references.add(step["give"])
        for recipe in routes["recipes"]:
            references.update(recipe["take"])
            references.update((recipe["give"], recipe["container"]))
            bag = self.new[recipe["container"]]
            self.assertGreaterEqual(bag["bagslots"], len(recipe["take"]))
            for component in recipe["take"]:
                self.assertLessEqual(self.items[component].get("size", 4), bag["bagsize"])
        self.assertEqual(references, set(self.items))
        rewards = {q["steps"][-1]["give"] for q in routes["quests"]}
        self.assertEqual(len(rewards), 10)
        self.assertEqual(rewards - {"Ivyshae Blade"},
                         {n for n, row in self.new.items() if not row["questitemflag"]})


if __name__ == "__main__":
    unittest.main()
