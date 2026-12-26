"""Exercise the six new Keeper contracts without starting an EQEmu service."""
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

import test_free_trade as native

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import velious_expeditions as v


class VeliousExpeditions(unittest.TestCase):
    def test_catalog_and_migration_are_in_sync(self):
        v.validate()
        self.assertEqual(v.HEADER.read_text(encoding="utf8"), v.header())
        self.assertEqual(v.MIGRATION.read_text(encoding="utf8"), v.compile_sql())
        sql = v.compile_sql()
        self.assertIn("id=995701 OR title_set=113", sql)
        self.assertIn("'the Velious Pathfinder',113", sql)
        self.assertIn("player_titlesets WHERE title_set=113", sql)
        self.assertNotIn("995503", sql)
        self.assertNotIn("title_set=102", sql)
        self.assertEqual(12, sql.count("INSERT INTO tasks "))
        self.assertEqual(54, sql.count("INSERT INTO task_activities "))
        self.assertEqual(21, sql.count("FROM spawn2 s JOIN spawnentry e"))
        self.assertEqual(19, sql.count("INSERT INTO nightcap_waypoints "))
        self.assertEqual(20, sql.count("expansion=2 AND bypass_expansion_check=0"))
        self.assertIn("zoneidnumber=128 AND short_name='sleeper'", sql)
        self.assertEqual(6, sql.count("INSERT INTO npc_types SELECT * FROM vel_keeper_copy;"))
        self.assertNotRegex(sql, r"(?im)^\s*(?:REPLACE|DELETE|TRUNCATE|UPDATE (?!vel_keeper_copy SET id=\d+,lastname='[a-z]+';))")
        self.assertNotRegex(sql, r"(?i)INSERT INTO (?:character|npc_spells|loot|player_|completed_|zone_state)")
        self.assertIn("ROLLBACK;", sql)
        self.assertIn("RESIGNAL;", sql)

    def test_catalog_rejects_conflicting_ids(self):
        with patch.dict(v.DUNGEONS[0]["bosses"][0], npc=v.DUNGEONS[1]["bosses"][0]["npc"]):
            with self.assertRaises(ValueError):
                v.validate()
        with patch.dict(v.POINTS[0], id=128):
            with self.assertRaises(ValueError):
                v.validate()
        with patch.dict(v.POINTS[0], id=113):
            with self.assertRaises(ValueError):
                v.validate()

    def test_crystal_coverage(self):
        marker = (v.ROOT / "server-mods/quests/global/999240.pl").read_text(encoding="utf8")
        zones = re.search(r"my \$velious = grep .*? qw\(([^)]*)\)", marker)[1].split()
        self.assertCountEqual([w["zone"] for w in v.POINTS], zones)

    def test_era_checked_before_allocations_and_on_resume(self):
        source = (v.ROOT / "server-mods/code/zone/dungeon_service.cpp").read_text(encoding="utf8")
        keeper = native.body(source, "bool Keeper(")
        self.assertLess(keeper.index("EffectiveEra(c)<required"), keeper.index("database.GetInstanceID("))
        self.assertLess(keeper.index("CanEnterZone("), keeper.index("database.GetInstanceID("))
        self.assertIn("Expeditions::ExpansionKeeper(keeper->GetNPCTypeID())", keeper)
        self.assertIn("if (required || native_managed || Managed())", keeper)
        self.assertIn("if (run.mode==Mode::Raid && !required)", keeper)
        self.assertIn("EffectiveEra(c)<required", native.body(source, "void Connected(Client *c)"))
        layout = native.body(source, "void PrivateSpawns(")
        self.assertIn("if (Expeditions::RequiredEra(*current.dungeon))", layout)
        self.assertIn("s.spawngroupID==999240", layout)
        for function in ("bool SelectSpawn(", "void PrivateSpawns(", "bool Keeper(", "void Connected(Client *c)"):
            self.assertNotRegex(native.body(source, function),
                                r"Set(?:MaxHP|HP|SpecialAbility|NPCSpells|Level)|ModifyNPCStat|ScaleNPC")

    def test_compiled_keeper_restrictions_rewards_and_titles(self):
        native.FreeTradeTests.compile_run(self, r'''
#include "zone/kunark_expeditions.h"
#include "common/earned_title_policy.h"
#include <cassert>
#include <set>
using namespace NightcapDungeon;
using namespace NightcapDungeon::Expeditions;
int main() {
 static_assert(Catalog.size()==39 && std::size(VeliousEncounters)==21);
 static_assert(9700 + Catalog.back().index*2 + 1 == 9777);
 static_assert(DungeonCount==23 && ItemEnd==960426);
 assert(!Lookup(128) && !Lookup(108) && !Lookup(124));
 assert(Keeper(30,0,998860)==FindDungeon(113));
 assert(Keeper(22,0,998812)==FindDungeon(186));
 assert(Keeper(21,0,998820)==FindDungeon(760));
 std::set<unsigned> npcs,spawns;
 NightcapTitles::Snapshot snapshot;
 unsigned index=0;
 for (const auto& d:Catalog) {
  assert(index==d.index);
  assert(RequiredEra(d)==(index<23 ? 0 : index<33 ? 1 : 2));
  assert(ExpansionKeeper(d.keeper)==(index>=23));
  assert(Kunark(d)==(index>=23 && index<33));
  ++index;
  if (RequiredEra(d)!=2) continue;
  assert(Keeper(d.zone,0,d.keeper)==Lookup(d.zone));
  assert(Keeper(d.zone,37,d.keeper)==Lookup(d.zone));
  assert(!Keeper(22,0,d.keeper) && !Keeper(d.zone,0,999240));
  unsigned ordinal=0;
  for (const auto& b:Objectives) if (b.zone==d.zone) {
   ++ordinal;
   assert(b.objective==ordinal && b.final==(ordinal==d.count));
   assert(npcs.insert(b.npc).second && spawns.insert(b.spawn).second);
  }
  assert(ordinal==d.count);
  assert(FinalBossItem(d.index,d.band,1,Quality::Ascended)==0);
  for (auto mode:{Mode::Grind,Mode::Raid}) {
   for (unsigned design=0;design<SharedDesigns;++design) {
    for (auto roll:{0u,8999u,9000u,9999u}) {
     assert(IsReward(SharedItem(d.band,design,RollQuality(mode,roll))));
    }
   }
  }
  snapshot.raid_zones.insert(d.zone);
  snapshot.clear_zones.insert(d.zone);
 }
 assert(NightcapTitles::Earned(*NightcapTitles::Find(1900000016),snapshot));
 assert(NightcapTitles::Earned(*NightcapTitles::Find(1900000017),snapshot));
 assert(!NightcapTitles::Earned(*NightcapTitles::Find(1900000018),snapshot));
 assert(!NightcapTitles::Earned(*NightcapTitles::Find(1900000019),snapshot));
}
''')


if __name__ == "__main__":
    unittest.main()
