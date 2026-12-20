"""Exact scope, progression, socket opportunity cost and player-facing IDs."""
from pathlib import Path
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "wiki"))
import raid_trophies as trophies
import trophy_catalog as wiki


class TrophyTests(unittest.TestCase):
    def test_progression(self):
        before = trophies.baseline()
        rows = list(trophies.upgraded())
        self.assertEqual(len(before), 25)
        self.assertEqual(len({r["id"] for r in rows}), 100)
        for old in before:
            level = 50 if old["id"] <= 963215 else 55 if old["id"] <= 963222 else 60
            last = old
            for t, suffix in enumerate(("", " (Polished)", " (Exalted)", " (Ascended)")):
                row = next(r for r in rows if r["id"] == old["id"] + t * 32)
                self.assertEqual(row["Name"], old["Name"] + suffix)
                self.assertLess(len(row["Name"].encode("ascii")), 64)
                self.assertLess(row["id"], 1 << 20)
                for k in old.keys() - trophies.STATS - {"Name", "id"}:
                    self.assertEqual(row[k], old[k])
                self.assertEqual((row["reqlevel"], row["reclevel"], row["slots"], row["augtype"],
                                  row["loregroup"], row["nopet"]), (level, level, 1 << 17, 1 << 21, -1, 1))
                for stat in trophies.STATS:
                    self.assertGreaterEqual(row[stat], last[stat])
                    if t and row[stat]:
                        self.assertGreater(row[stat], last[stat])
                self.assertGreater(row["hp"] + row["mana"], last["hp"] + last["mana"])
                last = row
            # Retained Ascended Hunt alternatives give 145 HP and 145 mana.
            self.assertGreater(last["hp"] + last["mana"], 290)
        self.assertEqual((ROOT / "docs/items/raid-trophies/stats.md").read_text(encoding="utf-8"), trophies.table())

    def test_specialties(self):
        rows = {row["id"]: row for row in trophies.upgraded()}
        for offset in range(0, 128, 32):
            for stat, families in (("ac", [963203, 963213, 963221, 963224]),
                                   ("attack", [963211, 963220, 963226]),
                                   ("healamt", [963209, 963200, 963223]),
                                   ("spelldmg", [963207, 963201, 963225])):
                values = [rows[i+offset][stat] for i in families]
                self.assertEqual(values, sorted(set(values)))
            for stat, best in (("hp", 963224), ("ac", 963224), ("attack", 963226),
                               ("healamt", 963223), ("spelldmg", 963225)):
                high = rows[best+offset][stat]
                self.assertEqual([r["id"] for r in rows.values()
                                  if 963200+offset <= r["id"] <= 963228+offset and r[stat] >= high], [best+offset])

    def test_guide_agrees_with_game(self):
        data = json.loads((ROOT / "wiki/catalog.json").read_bytes())
        articles = [{"title": z["slug"], "slug": "zone-"+z["slug"], "body": ""} for z in data["zones"]]
        pages = {r["slug"]: r for r in wiki.add_raid_rewards(articles + [{"slug": "items", "body": ""}])}
        for row in trophies.upgraded():
            page = pages["item-"+str(row["id"])]
            self.assertEqual(page["title"], row["Name"])
            self.assertIn(f'Level {row["reqlevel"]} ', page["body"])
            for stat in trophies.STATS:
                if row[stat]:
                    self.assertIn(f'{row[stat]} {wiki.label(stat)}', page["body"].split("<table>")[0])
            for tier in range(4):
                base = 963200 + (row["id"] - 963200) % 32
                self.assertIn(f'item-{base+32*tier}.html', page["body"])

    def test_migration_is_definition_only(self):
        sql = trophies.migration()
        self.assertIn("ROLLBACK", sql)
        self.assertIn("FOR UPDATE", sql)
        self.assertIn("IF @matches<>100", sql)
        self.assertNotRegex(sql.lower(), r"inventory|character_data|lootdrop|loottable|delete from|replace into")
