"""Grind-only Thought Destroyer. Exercise the live C++ bodies and the recovery SQL."""
import json
import math
import re
import sqlite3
import sys
import unittest
from pathlib import Path

import test_free_trade as native

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from hate_layout import deployed_population

ZONE = ROOT / 'server-mods/code/zone'
SERVICE = (ZONE / 'dungeon_service.cpp').read_text()


class HateGrind(unittest.TestCase):
    def test_catalog_and_spacing(self):
        rows, sources = deployed_population()
        self.assertEqual(len(rows), 223)
        header = (ZONE.parent / 'common/dungeon_catalog.h').read_text()
        actual = re.findall(r'WHEN (\d+) THEN (\d+)', header)
        self.assertEqual([(int(a), int(b)) for a, b in actual], list(sources.items()))
        self.assertEqual({r['spawn_id'] for r in rows if r['boss_id']}, {2172, 2168, 2059, 1996})
        self.assertFalse(any(r['spawn_id'] == 9458862 or r['group_id'] == 48315 for r in rows))
        for r in rows:
            self.assertGreater(math.hypot(r['x'] + 300, r['y'] + 645), 230 if r['boss_id'] else 91)
        points = json.loads((ROOT / 'docs/dungeons/hate-layout-20261029/install-rows.json').read_bytes())
        grids = points['grid_entries']
        self.assertEqual(len(grids), 255)
        for a, b in zip(grids, grids[1:]):
            if a['gridid'] != b['gridid']:
                continue
            x, y = a['x'] + 300, a['y'] + 645
            dx, dy = b['x'] - a['x'], b['y'] - a['y']
            t = min(1, max(0, -(x * dx + y * dy) / (dx * dx + dy * dy or 1)))
            self.assertGreater(math.hypot(x + t * dx, y + t * dy), 90)

    def test_owner_timer_survives_reset_but_never_crosses_owners_or_modes(self):
        boot = native.body(SERVICE, 'bool Boot(')
        self.assertIn('if (HateGrind::Enabled(current.dungeon->zone, current.mode))', boot)
        query = boot[boot.index('"SELECT MAX(t.respawn_at)'):boot.index('current.owner, HateGrind::Spawn, Millis()')]
        sql = ''.join(re.findall(r'"([^"]*)"', query)).replace('{}', '?')
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE nightcap_dungeon_runs(run_id, owner_id, zone_id, mode, retired);
            CREATE TABLE nightcap_dungeon_respawns(run_id, spawn_id, respawn_at);
            INSERT INTO nightcap_dungeon_runs VALUES
              ('reset',1,186,0,1),('new',1,186,0,0),('other',2,186,0,0),
              ('raid',1,186,1,0),('legacy',1,76,0,0);
            INSERT INTO nightcap_dungeon_respawns VALUES
              ('reset',9458862,12345),('reset',1846,20000),('other',9458862,40000),
              ('raid',9458862,70000),('legacy',9458862,70000);
        """)
        def deadline(owner, now):
            return db.execute(sql, (owner, 9458862, now)).fetchone()[0]
        self.assertEqual(deadline(1, 12344), 12345)
        self.assertIsNone(deadline(1, 12345))
        self.assertEqual(deadline(2, 12345), 40000)
        self.assertIsNone(deadline(3, 0))
        db.execute("INSERT INTO nightcap_dungeon_respawns VALUES ('new',9458862,55555)")
        self.assertEqual(deadline(1, 12346), 55555)

    def test_native_timer_bounds_and_checkpoint(self):
        spawn = (ZONE / 'spawn2.cpp').read_text()
        native.FreeTradeTests.compile_run(self, r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <unordered_map>
using uint32 = uint32_t;
struct Zone {
 struct { bool high=false; uint32 Int(uint32 a,uint32 b) {return high?b:a;} } random;
} game;
Zone *zone=&game;
struct Spawn2 {uint32 m_respawn_time=43200,variance_=4320;uint32 resetTimer();};
uint64_t now_ms=1800000000000ULL;
uint64_t Millis(){return now_ms;}
bool Managed(){return true;}
std::map<uint32_t,uint64_t> respawns;
''' + native.body(spawn, 'uint32 Spawn2::resetTimer()') +
            native.body(SERVICE, 'uint32_t RespawnDelay(') + native.body(SERVICE, 'void RestoreTimers(') + r'''
int main() {
 Spawn2 point;
 assert(point.resetTimer()==41040000);
 game.random.high=true;
 assert(point.resetTimer()==45360000);
 respawns[9458862]=now_ms+point.resetTimer();
 respawns[1846]=now_ms+640000;
 std::unordered_map<uint32_t,uint32_t> timers{{58862,1234}};
 now_ms+=1234;
 RestoreTimers(timers);
 assert(timers.size()==2 && timers.at(9458862)==45358766 && timers.at(1846)==638766);
 now_ms+=45358765;
 assert(RespawnDelay(9458862)==1);
 ++now_ms;
 assert(RespawnDelay(9458862)==0);
}
''')

    def test_native_quest_pool_once_and_public_fallthrough(self):
        loot = native.body((ZONE / 'loot.cpp').read_text(), 'void NPC::AddLootTable(uint32')
        policy = native.body(loot, 'if (NightcapDungeon::HateGrind::Matches')
        self.assertLess(loot.index('if (m_resumed_from_zone_suspend)'), loot.index(policy))
        self.assertLess(loot.index(policy), loot.index('GlobalLootMultiplier'))
        native.FreeTradeTests.compile_run(self, r'''
#include "zone/hate_grind.h"
#include <cassert>
namespace NightcapDungeon {bool managed=true; bool Managed(){return managed;}}
struct Zone {uint32_t id=186; uint32_t GetZoneID(){return id;}} game;
Zone *zone=&game;
uint32_t point=9458862,npc=186150;
uint32_t GetSpawnPointID(){return point;}
uint32_t GetNPCTypeID(){return npc;}
int pools=0,ordinary=0;
void AddLootDropTable(int id,int limit,int minimum){assert(id==5041 && limit==1 && minimum==1);++pools;}
void feed(int loottable_id,bool is_global){
''' + policy + r'''
 ++ordinary;
}
int main(){
 feed(2681,false);feed(2681,true);feed(123,true);
 assert(pools==1 && ordinary==0);
 point=58862;feed(2681,false);feed(400,true);
 point=9458862;NightcapDungeon::managed=false;feed(2681,false);
 NightcapDungeon::managed=true;npc=76002;feed(2681,false);
 assert(pools==1 && ordinary==4);
}
''')
