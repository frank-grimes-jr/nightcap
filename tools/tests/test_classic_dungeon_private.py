"""Run the native private-spawn constructor for fresh and recovered Sky runs."""
import json
from pathlib import Path
import unittest
import test_free_trade as native

ROOT=Path(__file__).resolve().parents[2]

class PrivateSky(unittest.TestCase):
    def test_actual_native_reconstruction_and_fail_closed_population(self):
        rows=json.loads((ROOT/'docs/dungeons/classic-expansion-20261022/install-rows.json').read_text())['nightcap_dungeon_spawns']
        values=',\n'.join('{'+','.join(json.dumps(str(r[k])) for k in
            ('spawn_id','group_id','npc_id','x','y','z','heading','respawn','grid_id'))+',"0"}' for r in rows)
        import sys
        sys.path.insert(0, str(ROOT / 'tools'))
        from hate_layout import deployed_population
        hate,sources=deployed_population()
        self.assertEqual((len(hate),len(sources)),(223,47))
        policies={r['id']:r for r in json.loads((ROOT/'docs/dungeons/hate-layout-20261029/spawn-policy.json').read_text())}
        hate_values=',\n'.join('{'+','.join(json.dumps(str(r[k])) for k in
            ('spawn_id','group_id','npc_id','x','y','z','heading','respawn','grid_id'))+','+json.dumps(str(policies.get(sources.get(r['spawn_id'],r['spawn_id']),{}).get('variance',0)))+'}' for r in hate)
        function=native.body((ROOT/'server-mods/code/zone/dungeon_service.cpp').read_text(),'void PrivateSpawns(')
        code=r'''
#include "zone/kunark_expeditions.h"
#include "zone/hate_grind.h"
#include <algorithm>
#include <array>
#include <cassert>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
using namespace NightcapDungeon;
namespace Spawn2Repository {
 struct Spawn2 {uint32_t id=0,spawngroupID=0,respawntime=0,pathgrid=0,variance=0; int version=0,_condition=0,cond_value=0; float x=0,y=0,z=0,heading=0;std::string zone;};
 Spawn2 NewEntity(){return {};}
}
namespace Strings {uint32_t ToUnsignedInt(const char *s){return std::stoul(s);}}
namespace Lantern {bool owned=false;}

namespace fmt {std::string format(const char *,const char *,uint32_t id){assert(id==71 || id==76 || id==186);return "private";}}
struct Result {
 std::vector<std::array<std::string,10>> rows;
 struct Iterator {
  Result *r;size_t i;
  const char *operator[](size_t n){return r->rows.at(i).at(n).c_str();}
  void operator++(){++i;}bool operator!=(Iterator b){return i!=b.i;}
 };
 Iterator begin(){return {this,0};}Iterator end(){return {this,rows.size()};}
 size_t RowCount(){return rows.size();}
} result;
Result Query(const std::string&){return result;}
struct Groups {std::set<uint32_t> ids;bool GetSpawnGroup(uint32_t id){return ids.count(id);}};
struct Zone {Groups spawn_group_list;} z;
Zone *zone=&z;
struct {void LoadSpawnGroupsByID(uint32_t id,Groups *g){g->ids.insert(id);}} content_db;
struct {const Dungeon *dungeon=FindDungeon(71);Mode mode=Mode::Grind;} current;
bool managed=true,healthy=true;
bool Managed(){return managed;}
namespace Highkeep {void Layout(std::vector<Spawn2Repository::Spawn2>&){}}
bool RequiredSpawn(uint32_t id){for(const auto &b:Bosses)if(b.zone==71 && b.spawn==id)return true;return false;}
'''+function+'\nint main(){result.rows={'+values+r'''};
 // A fresh or resumed private Hole keeps every original point location and group.
 current.dungeon=FindDungeon(39);
 std::vector<Spawn2Repository::Spawn2> hole;
 for(const auto &b:Bosses) if(b.zone==39) {
  auto point=Spawn2Repository::NewEntity();point.id=b.spawn;point.spawngroupID=123;
  point.x=-100;point.y=150;point.z=-10;hole.push_back(point);
 }
 assert(hole.size()==5);
 for(unsigned boot=0;boot<2;++boot) {
  PrivateSpawns(hole);assert(healthy && hole.size()==5);
  for(const auto &p:hole)assert(p.spawngroupID==123 && p.x==-100 && p.y==150 && p.z==-10);
 }
 current.dungeon=FindDungeon(71);
 // Checkpoint may have no dynamic Sirran (normal native managed reload).
 // Private canonical points must reconstruct every service on either boot.
 for(unsigned boot=0;boot<2;++boot){
  std::vector<Spawn2Repository::Spawn2> spawns;
  auto public_point=Spawn2Repository::NewEntity();public_point.id=2666;
  public_point.spawngroupID=123;spawns.push_back(public_point);
  PrivateSpawns(spawns);assert(healthy && spawns.size()==13 && spawns[0].id==2666);
  unsigned services=0;std::set<uint32_t> ids;
  for(const auto &s:spawns){assert(ids.insert(s.id).second);if(s.id>=9200005 && s.id<=9200011)++services;}
  assert(services==7);
 }
 managed=false;std::vector<Spawn2Repository::Spawn2> public_spawns;
 PrivateSpawns(public_spawns);assert(public_spawns.empty());
 managed=true;result.rows.pop_back();PrivateSpawns(public_spawns);
 assert(!healthy && public_spawns.empty());
 // A saved Hate checkpoint looks up the moved public base point by its ID.
 // The private definition must replace that EC pose, never append a duplicate.
 healthy=true;current.dungeon=FindDungeon(76);
 result.rows={{{"9100012","998812","998812","-337.08","-374.8","2","0","86400","0","0"}}};
 for(unsigned load=0;load<2;++load){
  std::vector<Spawn2Repository::Spawn2> hate;
  if(load){auto ec=Spawn2Repository::NewEntity();ec.id=9100012;ec.x=-346;ec.y=-1570;ec.zone="ecommons";hate.push_back(ec);}
  PrivateSpawns(hate);PrivateSpawns(hate);
  assert(healthy && hate.size()==1 && hate[0].zone=="hateplane");
  assert(hate[0].x>-338 && hate[0].x<-337 && hate[0].y>-375 && hate[0].y<-374);
  assert(hate[0].spawngroupID==998812 && zone->spawn_group_list.GetSpawnGroup(998812));
 }
 healthy=true;current.dungeon=FindDungeon(186);
 result.rows={'''+hate_values+r'''};
 std::vector<Spawn2Repository::Spawn2> raid;
 for (auto mode : {Mode::Raid,Mode::Grind}) {
  current.mode=mode;
  std::vector<Spawn2Repository::Spawn2> next(3);
  next[0].id=1996;next[0].zone="hateplane";next[0].z=197;
  next[1].id=58862;next[1].zone="hateplaneb";
  for (unsigned load=0;load<3;++load) {
   // Fresh boot, previous 223-point checkpoint, and repeated load.
   if(load==1)next=raid;
   PrivateSpawns(next);
   assert(healthy && PrivateSpawnCount(186)==223 && next.size()==(mode==Mode::Grind ? 224u : 223u));
   std::set<uint32_t> ids;
   for(const auto &s:next){
    assert(s.zone=="hateplaneb" && ids.insert(s.id).second);
    if(s.id==1996 || s.id==2059 || s.id==2168)assert(s.variance==77760);
    if(s.id==1996)assert(s.z>69);
    if(s.id==1846)assert(s.spawngroupID==2039 && s.x==-214 && s.y==-615);
   }
   assert(ids.count(1846) && ids.count(1996) && ids.count(2172) && ids.count(9100012) && !ids.count(58862));
   if(mode==Mode::Raid){assert(!ids.count(9458862));raid=next;continue;}
   for(size_t i=0;i<raid.size();++i){
    const auto &r=raid[i];const auto &g=next[i];
    assert(r.id==g.id && r.spawngroupID==g.spawngroupID && r.pathgrid==g.pathgrid);
    assert(r.x==g.x && r.y==g.y && r.z==g.z && r.heading==g.heading);
    assert(r.respawntime==g.respawntime && r.variance==g.variance);
   }
   const auto &s=next.back();
   assert(s.id==9458862 && s.spawngroupID==48315 && zone->spawn_group_list.GetSpawnGroup(48315));
   assert(s.x==-300 && s.y==-645 && s.z==3 && s.heading==311);
   assert(s.respawntime==43200 && s.variance==4320 && !s.pathgrid && !s._condition && s.cond_value==1);
  }
 }
 result.rows.pop_back();std::vector<Spawn2Repository::Spawn2> incomplete(2);
 PrivateSpawns(incomplete);assert(!healthy && incomplete.empty());
}
'''
        native.FreeTradeTests.compile_run(self,code)

if __name__=='__main__':unittest.main()
