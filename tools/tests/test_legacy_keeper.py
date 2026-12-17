"""Exercise the deployed keeper branch with a simulated legacy reservation."""
import unittest
from pathlib import Path
import test_free_trade as native

class LegacyKeeper(unittest.TestCase):
    def test_legacy_menu_and_release(self):
        root=Path(__file__).resolve().parents[2]
        keeper=native.body((root/'server-mods/code/zone/dungeon_service.cpp').read_text(),'bool Keeper(')
        branch=keeper[keeper.index('auto legacy='):keeper.index('if (action=="claim rewards")')]
        self.assertNotIn('return false',branch)
        self.assertNotIn('DELETE FROM instance_list ',branch)
        self.assertIn('DELETE FROM instance_list_player WHERE id={} AND charid={}',branch)
        self.assertIn("COALESCE(i.notes,'')=''",branch)
        native.FreeTradeTests.compile_run(self,r'''
#include "common/dungeon_policy.h"
#include <cassert>
#include <map>
#include <ctime>
#include <string>
#include <stdexcept>
using namespace NightcapDungeon;
using namespace std;
bool corpse=false,inside=false,enabled=true,removedSelf=false,moved=false;
int native_id=102;
string generation="start",msg;
bool Enabled(){return enabled;}
bool StorageReady(){return true;}
bool CatalogReady(){return true;}
int Now(){return 1;}
struct Mock{
 unsigned CharacterID(){return 29;}
 bool IsDead(){return false;} bool IsEngaged(){return false;}
 bool IsCasting(){return false;} bool IsAIControlled(){return false;} bool IsLooting(){return false;}
 int GetInstanceID(){return inside?102:0;}
 int safe_x=0,safe_y=0,safe_z=0,safe_heading=0;
 template<class...T>void Message(int,const char* s,T...){msg=s;}
 template<class...T>void MovePC(T...){moved=true;}
} client,*c=&client,*zone=&client;
Mock *GetZoneVersionWithFallback(int,int){return c;}
namespace Chat{enum{Yellow,White};}
namespace Saylink{string Silent(string,string s){return s;}}
namespace Strings{int ToUnsignedInt(const char*s){return stoi(s);}}
namespace fmt{
 template<class...T>string format(string s,T...){return s;}
 string format(string s,uint32_t a,int b,const char* g){return s+to_string(a)+to_string(b)+g;}
}
struct Transaction{void Commit(){}};
struct Rows{
 int n;
 int RowCount(){return n;} int RowsAffected(){return n;}
 const char** begin(){static const char* data[2];data[0]="102";data[1]=generation.c_str();return data;}
};
Rows Query(string q){
 if(q.find("character_corpses")!=string::npos)return {corpse?1:0};
 if(q.find("DELETE")==0)removedSelf=true;
 return {1};
}
map<uint32_t,pair<string,time_t>> confirmations;
bool attempt(const Dungeon *d,string action){
 msg.clear();removedSelf=moved=false;
 struct {string id;}run{};
 bool native_managed=false;
 try{
'''+branch+r'''
 }catch(const exception&){return false;}
 return false;
}
int main(){
 for(const auto& item:Dungeons){
  auto d=&item;
  assert(attempt(d,"hail") && msg.find("Old instance")!=string::npos);
  assert(!attempt(d,"confirm reset")&&!removedSelf);
  assert(attempt(d,"raid")&&!removedSelf);
  assert(attempt(d,"grind")&&!removedSelf);
  assert(attempt(d,"reset"));generation="changed";
  assert(!attempt(d,"confirm reset")&&!removedSelf);generation="start";
  assert(attempt(d,"reset"));corpse=true;
  assert(!attempt(d,"confirm reset")&&!removedSelf);corpse=false;
  assert(attempt(d,"reset"));inside=true;
  assert(!attempt(d,"confirm reset")&&!removedSelf);inside=false;
  assert(attempt(d,"reset"));confirmations[29].second=0;
  assert(!attempt(d,"confirm reset")&&!removedSelf);
  assert(attempt(d,"reset"));assert(attempt(d,"confirm reset")&&removedSelf&&!moved);
  assert(!attempt(d,"confirm reset")&&!removedSelf);
 }
}
''')
