"""Compile the production death-roll and native loot quality paths with controlled inputs."""
import json
from pathlib import Path
import sys
import unittest
import test_free_trade as native

sys.path.insert(0, str(native.ROOT / "tools"))
import type7_drops as drops
sys.path.insert(0, str(native.ROOT / "wiki"))
import type7_catalog as wiki


class Type7Tests(unittest.TestCase):
    def setUp(self):
        self.data = drops.catalog()
        self.rows = list(drops.items(self.data))

    def test_generated(self):
        self.assertEqual(drops.header(self.data), drops.HEADER.read_text(encoding="utf-8"))
        self.assertEqual(drops.table(self.data), drops.TABLE.read_text(encoding="utf-8"))
        self.assertEqual(len(set(r["Name"] for r in self.rows)), 192)
        self.assertEqual({r["id"] for r in self.rows},
                         {186400 + i + t*200000 for t in range(4) for i in range(48)})
        for i, row in enumerate(self.rows):
            self.assertLess(len(row["Name"].encode("ascii")), 64)
            self.assertEqual((row["augtype"], row["itemtype"], row["augrestrict"], row["augdistiller"],
                              row["nopet"], row["loregroup"], row["stackable"]), (64, 54, 0, 0, 1, 0, 0))
            self.assertEqual(row["reqlevel"], (1, 15, 30, 45, 55, 60)[i // 32])
            self.assertEqual(row["reqlevel"], row["reclevel"])
            for distance in (1 if i % 4 else 0, 32 if i >= 32 else 0):
                if not distance:
                    continue
                prior = self.rows[i - distance]
                self.assertTrue(all(row[k] >= prior[k] for k in drops.LABELS))
                self.assertTrue(any(row[k] > prior[k] for k in drops.LABELS))

    def test_coverage_and_stacked_budget(self):
        self.assertEqual(self.data["slots"], {"Accessory": [0,1,3,4,5,6,8,15,16,20],
                                              "Armor": [2,7,9,10,12,17,18,19], "Held": [11,13,14]})
        # One socket in each position, no cap, choose the best item independently per stat.
        def totals(level, tier):
            pool = [r for r in self.rows if r["reqlevel"] == level and r["id"] // 200000 == tier]
            return {k: sum(max(r[k] for r in pool if r["slots"] & 1 << i) for i in range(21))
                    for k in drops.LABELS}
        self.assertEqual(totals(1, 0)["hp"], 145)
        self.assertEqual(totals(1, 0)["spelldmg"], 0)
        for level, hp, ac, output in [(45, 900, 80, 95), (55, 1135, 98, 160), (60, 1280, 106, 160)]:
            stats = totals(level, 3)
            self.assertEqual((stats["hp"], stats["ac"], stats["healamt"], stats["spelldmg"]),
                             (hp, ac, output, output))
        self.assertEqual(totals(55, 3)["attack"], 135)
        self.assertEqual(totals(55, 3)["mana"], 1210)
        self.assertEqual(totals(60, 3)["mana"], 1355)
        self.assertEqual(totals(60, 3)["attack"], 148)

    def test_dragonstone_deltas_by_profile_and_quality(self):
        for opal, stone in zip(self.rows[128:160], self.rows[160:], strict=True):
            self.assertEqual(stone['id'], opal['id'] + 8)
            self.assertEqual(stone['slots'], opal['slots'])
            self.assertEqual(stone['Name'], opal['Name'].replace('Deepfire Opal', 'Prismatic Dragonstone'))
            for stat in ('healamt', 'spelldmg', 'accuracy'):
                self.assertEqual(stone[stat], opal[stat])
            for stat in ('hp', 'mana', 'endur', 'ac', 'attack', 'mr', 'fr', 'cr'):
                self.assertIn(stone[stat] - opal[stat], range(11 if stat in ('hp', 'mana', 'endur') else 2))

    def test_native_awards(self):
        code = (Path(__file__).parent / "fixtures/type7_drops.cpp").read_text()
        source = (native.CODE / "zone/zone_hunt.cpp").read_text(encoding="utf-8")
        loot = (native.CODE / "zone/loot.cpp").read_text(encoding="utf-8")
        award = native.body(source, "void AwardType7(")
        tier = native.body(loot, "if (item2->ID < 200000 &&")
        values = [f'database.items[{i}] = EQ::ItemData{{{r["id"]}, {r["slots"]}, 64, {r["reqlevel"]}, '
                  f'54, 0, 0, false, true, {json.dumps(r["Name"])} }};' for i, r in enumerate(self.rows)]
        self.assertEqual(len(self.data["zones"]), 74)
        for z in self.data["zones"]:
            values.append(f'static_assert(Expansion({z["id"]}) == {z["expansion"]});')
        for era, zone in enumerate((17, 89)):
            for current in (-1, 0, 1, 2, 3):
                for level in (0, 1, 14, 15, 29, 30, 44, 45, 54, 55, 70):
                    expected = -1
                    if level and era <= current <= 2:
                        expected = sum(level >= l for l in [15, 30, 45] + ([55] if era else []))
                    values.append(f"static_assert(Band({zone},{current},{level}) == {expected});")
        code = code.replace("// INSERT_CATALOG", "\n".join(values))
        code = code.replace("// INSERT_AWARD", award).replace("// INSERT_TIER_ROLL", tier)
        native.FreeTradeTests.compile_run(self, code)

    def test_wiki_matches_definitions(self):
        pages = {a["slug"]: a for a in wiki.add_type7_rewards([{"slug": "items", "body": ""}])}
        self.assertEqual(len(pages), 194)
        for row in self.rows:
            page = pages[f'item-{row["id"]}']
            self.assertEqual(page["title"], row["Name"])
            if row["reqlevel"] == 60:
                self.assertIn("1.5%", page["body"])
                self.assertIn("0.5%", page["body"])
                self.assertIn("kunark-raids.html#dragonstones", page["body"])
                self.assertNotIn("has a 2% chance", page["body"])
            self.assertIn(f'<p>{drops.stats(row)}.</p>', page["body"])
        for zone in self.data["zones"]:
            self.assertIn(f'<code>{zone["short"]}</code>', pages["type-7-augments"]["body"])

    def test_socket_fit(self):
        source = (native.CODE / "common/item_instance.cpp").read_text(encoding="utf-8")
        methods = "\n".join(native.body(source, "bool EQ::ItemInstance::" + method + "(")
                            for method in ("AvailableWearSlot", "IsAugmentSlotCompatible"))
        native.FreeTradeTests.compile_run(self, r"""
#include "common/type7_drops.h"
#include <cassert>
using uint32=uint32_t;
using int32=int32_t;
#define RuleB(category,rule) false
namespace EQ {
namespace invslot { constexpr int EQUIPMENT_BEGIN=0, EQUIPMENT_END=22; }
namespace invaug { constexpr int SOCKET_BEGIN=0, SOCKET_END=5; }
struct Host {
 bool IsClassCommon() const { return true; }
 uint32 Slots=0;
 unsigned AugSlotType[6]={7,4,20,21,22,7};
 bool AugSlotVisible[6]={true,true,true,true,true,false};
};
struct ItemInstance {
 Host* m_item;
 bool AvailableWearSlot(uint32) const;
 bool IsAugmentSlotCompatible(int32,int32) const;
};
}
namespace NightcapOrnaments {
 int Socket(const EQ::Host&) { return 2; }
 int SocketType(const EQ::Host&) { return 20; }
}
""" + methods + r"""
int main(){
 EQ::Host host;
 EQ::ItemInstance inst{&host};
 for(int s=-1;s<=6;++s) { assert(inst.IsAugmentSlotCompatible(64,s)==(s==0)); }
 for(int slot=0;slot<23;++slot) {
  host.Slots=1u<<slot;
  int fits=0;
  for(auto p:NightcapType7::Profiles) { fits+=inst.AvailableWearSlot(p.slots); }
  const int expected=slot>20 ? 0 : ((1u<<slot)&923268) ? 2 : 3;
  assert(fits==expected);
 }
}
""")

    def test_placement(self):
        source = (native.CODE / "zone/attack.cpp").read_text(encoding="utf-8")
        prepare = native.body(source, "auto prepare_corpse =")
        steps = ["PrepareLoot(", "PrepareRaidAugment(", "AwardOrnament(", "NightcapHunt::Award(",
                 "AwardType7(*this, hunt_owned || is_merchant || is_ldon_treasure, type7_rolled)",
                 "type7_rolled ? type7_roll", "new Corpse("]
        positions = [prepare.index(step) for step in steps]
        self.assertEqual(positions, sorted(positions))


if __name__ == "__main__":
    unittest.main()
