"""Native projection for the two Kael layouts. Exercise both directions."""
from pathlib import Path
import json
import unittest
from test_multiclass_spell_access import SpellAccess

ROOT = Path(__file__).resolve().parents[2]
ZONE = ROOT / "server-mods/code/zone"


class Kael(unittest.TestCase):
    def test_routes(self):
        source = (ZONE / "velious_kael.h").read_text().replace("#pragma once", "")
        originals = json.loads((ROOT / "docs/quests/warhelm/secondary-content.json").read_bytes())
        test = r"""
#include <cassert>
struct Point { int number, target_zone_id, target_zone_instance; float target_x, target_y, target_z, target_heading; };
int main() {
 using namespace VeliousKael;
 static_assert(!Stock(113,0) && !Stock(113,100) && !Stock(114,30113) && Stock(113,30113));
 for (auto area : {116,119,114}) {
  Point p{area==114 ? 43 : 2, 113, 0, 3, 4, 5, 6};
  Route(p,area,0,0,1); assert(!p.target_zone_instance);
  Route(p,area,0,1,2); assert(!p.target_zone_instance);
  Route(p,area,0,0,2); assert(p.target_zone_instance==30113);
  if (area==114) { assert(p.target_x==3190 && p.target_y==-133 && p.target_z==-395 && p.target_heading==384); }
  else { assert(p.target_x==3 && p.target_y==4 && p.target_z==5 && p.target_heading==6); }
 }
 for (auto area : {30,22,113}) {
  Point p{2,113,0}; Route(p,area,0,0,2); assert(!p.target_zone_instance);
 }
"""
        for p in originals["zone_points"]:
            test += """
 { Point p{%d,30,0};
   Route(p,113,0,0,2); assert(p.target_zone_id==30);
   Route(p,113,500,0,2); assert(p.target_zone_id==30);
   Route(p,113,30113,0,2); assert(p.target_zone_id==%d && !p.target_zone_instance);
   assert(p.target_x==%s && p.target_y==%s && p.target_z==%s && p.target_heading==%s);
 }
""" % tuple(p[k] for k in ("number","target_zone_id","target_x","target_y","target_z","target_heading"))
        SpellAccess.compile_and_run(self, "#include <initializer_list>\n" + source + test + "}\n")

    def test_credential_on_transfer_and_login(self):
        zoning = (ZONE / "zoning.cpp").read_text(encoding="utf8")
        self.assertLess(zoning.index("VeliousKael::Stock(target_zone_id, target_instance_id)"),
                        zoning.index("database.VerifyInstanceAlive(target_instance_id"))
        self.assertGreaterEqual(zoning.count("NightcapProgression::EffectiveEra(this) < 2"), 2)
        self.assertIn("VeliousKael::Stock", (ZONE / "nightcap_progression.cpp").read_text())
        spawn = (ZONE / "spawn2.cpp").read_text(encoding="utf8")
        section = spawn.split("if (VeliousKael::Stock(", 1)[1].split("NightcapDungeon::PrivateSpawns", 1)[0]
        for part in ("NightcapDungeon::Managed()", "is_global=1", "never_expires=1", "nightcap-velious-kael",
                     "VeliousKael::StockCriteria", "spawns.size() != 243"):
            self.assertIn(part, section)
        self.assertNotIn("UPDATE", section)
        self.assertNotIn("npc_types", section)
        self.assertNotIn("LoadSpawnGroupsByID", section)
        groups = (ZONE / "spawngroup.cpp").read_text(encoding="utf8")
        self.assertIn("VeliousKael::StockCriteria", groups)
        self.assertIn("npc_types.spawn_limit", groups)
        self.assertIn('ContentFilterCriteria::apply("spawnentry")', groups)
        saved = (ZONE / "zone_save_state.cpp").read_text(encoding="utf8")
        self.assertIn("VeliousKael::Stock(zoneid, zone->GetInstanceID()) ? VeliousKael::StockCriteria", saved)
        catalog = (ZONE / "velious_kael.h").read_text()
        self.assertIn("nightcap_kael_stock_disabled", catalog)
        self.assertIn("max_expansion=-1", catalog)


if __name__ == "__main__":
    unittest.main()
