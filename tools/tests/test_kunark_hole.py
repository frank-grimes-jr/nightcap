"""Public Hole manifest and actual C++ save, load and timer policy regression checks."""
import csv
import json
import math
from pathlib import Path
import sys
import unittest

import test_free_trade as native

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kunark_hole as hole
from kunark_hole_balance import epic_drops


class PublicHole(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = hole.rows(hole.DOC / "points.tsv")
        cls.source = hole.ROOT / "server-mods/code"

    def test_compiled_catalog_matches_all_homes(self):
        self.assertEqual(hole.render(), hole.DATA.read_text())
        reference = [r for r in self.rows.values() if r['ref_group']]
        self.assertEqual(len(reference), 369)
        self.assertEqual(len({(r['ref_y'], r['ref_x'], r['ref_z']) for r in reference}), 369)
        self.assertEqual({i for i, r in self.rows.items() if not r["ref_group"]},
                         {9100009, 3266083, 76517, 250540})
        self.assertEqual({i for i, r in self.rows.items() if r['grid'] != '0'},
                         {15751, 15761, 15764, 15799})
        actual = {tuple(float(r['loc_'+k]) for k in 'yxz') for r in self.rows.values()}
        self.assertEqual(len(actual), 373)
        for r in reference:
            a, b = (tuple(float(r[p+k]) for k in 'yxz') for p in ('loc_', 'ref_'))
            self.assertLessEqual(math.dist(a, b), 6)
            self.assertTrue(all(a[i] == b[i] for i in [0, 1]) or int(r['spawn']) in (15992, 16068, 21788, 16075))
        paths = json.loads((hole.DOC / 'paths.json').read_bytes())
        self.assertEqual(len(paths), 24)
        for path in paths.values():
            self.assertEqual(len(path["lengths"]), 2)
            self.assertLess(max(path["lengths"]), 40)
        geometry = json.loads((hole.DOC / 'keeper-geometry.json').read_bytes())
        self.assertEqual(geometry['coverage'], {'home': 373, 'grid': 115})
        self.assertEqual(len((hole.DOC / 'terrain-review.tsv').read_text().splitlines()), 1)

    def test_epic_and_progression_routes(self):
        def pools(npc):
            return {p: int(e.split(':')[1]) for p, r in self.rows.items() for e in r['pool'].split()
                    if int(e.split(':')[0]) == npc}

        for npc, point, seconds in [(39116, 16075, 172800), (39138, 9310000, 259200),
                                    (39080, 15952, 640), (39161, 15965, 640), (39041, 15848, 23400),
                                    (39063, 15901, 640), (39069, 15892, 2400), (39070, 15932, 640),
                                    (39205, 15849, 9000), (39167, 250540, 5400)]:
            self.assertEqual(pools(npc), {point: 100})
            self.assertEqual(int(self.rows[point]['seconds']), seconds)
        self.assertEqual(pools(39200), {p: 100 for p in (15882, 15883, 15884)})
        self.assertEqual(pools(39024), {15782: 80})
        self.assertEqual(self.rows[15782]['seconds'], '480')
        self.assertEqual(self.rows[15849]['variance'], '32')
        self.assertEqual(len(pools(39201)), 27)
        self.assertEqual(len(pools(39202)), 27)
        self.assertEqual(len(pools(39082)), 8)
        rate = sum(36 * c / int(self.rows[p]["seconds"]) for p, c in pools(39082).items())
        self.assertLess(abs(rate / (36 * (33/640 + 20/1200)) - 1), .03)
        for npc in [39042, 39148, 39083, 39154, 39155, 39165, 39115, 39126, 39127, 39038, 39086]:
            self.assertFalse(pools(npc))
        self.assertEqual(self.rows[15711]['variance'], '0')
        self.assertEqual(self.rows[9310000]['variance'], '43200')
        self.assertEqual(self.rows[16075]['variance'], '34560')

    def test_ovh_loot_attempts_and_guard_floor(self):
        old = epic_drops(17.625, .4, False)
        new = epic_drops(6, .4, True)
        self.assertEqual(old['dusty_tomes_per_hour'], 24.675)
        self.assertEqual(new['dusty_tomes_per_hour'], 9.471)
        self.assertEqual(new['guards_with_tome_per_hour'], 6)
        self.assertEqual(old['red_scales_per_hour'], .56)
        self.assertEqual(old['fights_with_scales_per_hour'], new['fights_with_scales_per_hour'])
        self.assertEqual(epic_drops(6, .4, True, 1)['dusty_tomes_per_hour'], 6)

    def test_public_policy_native(self):
        native.FreeTradeTests.compile_run(self, r'''
#include "zone/kunark_hole.h"
#include <cassert>
#include <vector>
#include <map>
using namespace KunarkHole;
struct Base {
    uint32_t id, spawngroupID=42, animation=3, pathgrid=0, respawntime=0, variance=0;
    float x=0,y=0,z=0,heading=0;
};
struct State {
    uint32_t spawn2_id, npc_id, spawngroup_id=42, is_corpse=0, is_zone=0;
    uint32_t grid=99, current_waypoint=9, anim=3, respawn_time=1, variance=2;
    float x=4,y=5,z=6,heading=7;
    int hp=350, loot=321;
};
struct Guard {
    uint32_t id=39024, table=12313, books=0;
    bool saved=false;
    bool IsResumedFromZoneSuspend() const {return saved;}
    uint32_t GetNPCTypeID() const {return id;}
    uint32_t GetLoottableID() const {return table;}
    bool HasItem(uint32_t i) const {assert(i==14382);return books>0;}
    void AddItem(uint32_t i,int n,bool equip) {assert(i==14382 && n==1 && !equip);++books;}
};
int main() {
    Guard guard;
    const auto group=Find(15782)->group;
    GuardTome(guard,15782,10114); GuardTome(guard,15783,group);
    guard.saved=true; GuardTome(guard,15782,group);
    guard.saved=false; guard.id=39135; GuardTome(guard,15782,group);
    assert(!guard.books);
    guard.id=39024; GuardTome(guard,15782,group); GuardTome(guard,15782,group);
    assert(guard.books==1);
    for(int era=-1;era<9;++era) {
        assert(Active(39,0,0,era)==(era>=1 && era<=5));
        assert(!Active(39,1,0,era) && !Active(39,0,1,era) && !Active(40,0,0,era));
    }
    std::vector<Base> rows;
    for(const auto &p : Pools) {
        assert(FindPool(p.group)==&p);
        int total=0;
        for(const auto &e : p.entries) total+=e.chance;
        assert(total==100);
    }
    for(const auto &h : Homes) {
        assert(Find(h.spawn)==&h && FindPool(h.group) && !RetiredSpawn(h.spawn));
        rows.push_back({h.spawn});
    }
    for(auto id : Retired) rows.push_back({id});
    for(auto id : {16075u,9310000u,76517u,250540u,9100009u,3266083u}) rows.push_back({id});
    assert(rows.size()==524);
    Layout(rows); Layout(rows);
    assert(rows.size()==373);
    for(auto &s : rows) {
        if(auto h=Find(s.id)) {
            assert(s.spawngroupID==h->group && s.x==h->x && s.y==h->y && s.z==h->z);
            assert(s.respawntime==h->seconds && s.variance==h->variance && s.pathgrid==h->grid);
            assert(!s.animation || s.id==15848);
        } else assert(s.spawngroupID==42);
    }
    std::vector<State> saved={{15965,39161},{15952,0},{15849,39042},{16078,39042},
        {16078,39042,42,1},{16078,39042,42,0,1},{15965,39083,0},{0,39165,0},
        {9310000,39138},{16075,39116},{15711,39157},{15989,39082}};
    Restore(saved);
    assert(saved.size()==10 && saved[0].x==525 && saved[0].y==903 && saved[0].z==-570);
    assert(saved[0].hp==350 && saved[0].loot==321 && !saved[0].grid && !saved[0].current_waypoint);
    assert(saved[1].npc_id==0 && saved[1].x==424 && saved[1].respawn_time==640);
    for(int i=2;i<8;i++) assert(saved[i].x==4 && saved[i].hp==350 && saved[i].loot==321);
    assert(saved[8].variance==0 && saved[9].anim==0);
    saved[0].x=415; saved[0].current_waypoint=4;
    Restore(saved);
    assert(saved.size()==10 && saved[0].x==415 && saved[0].current_waypoint==4);
    DiscardPublicGroups(saved);
    assert(saved.size()==6);
    std::map<uint32_t,uint32_t> timers={{15849,20000},{16078,25000},{15711,4289331000u},
        {16075,120500},{9310000,76500000}};
    TimersForPublicHole(timers);
    assert(timers[15849]==25000 && timers[15711]==1200000);
    assert(timers[16075]==120500 && timers[9310000]==76500000);
}
''')

    def test_integration_points(self):
        loader = (self.source / "zone/spawn2.cpp").read_text()
        restore = (self.source / "zone/zone_save_state.cpp").read_text()
        self.assertIn("if (KunarkHole::Enabled(zone))", loader)
        self.assertLess(loader.index("KunarkHole::Layout(spawns)"), loader.index("zone->LoadZoneState"))
        for name in ("zone_spawns", "spawn2s"):
            self.assertIn("if (public_hole) { KunarkHole::Layout(" + name + "); }", restore)
        self.assertLess(restore.index("KunarkHole::Restore(spawn_states)"), restore.index("GetLootdropIds(spawn_states)"))
        catalog = (self.source / "common/dungeon_catalog.h").read_text()
        for slot, (point, npc) in enumerate([(15787,39132),(15836,39037),(15730,39006),
                                             (15747,39141),(15935,39162)], 1):
            self.assertIn(f"{{39,{point},{npc},{slot}," + ("true" if slot == 5 else "false"), catalog)


if __name__ == "__main__":
    unittest.main()
