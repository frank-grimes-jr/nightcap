"""Extract actual native policy functions into a deterministic no-DB C++ fixture.
Run --emit DIR then compile DIR/test.cpp with C++20; no gameplay runtime required.
"""
import argparse
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'server-mods/code/zone/nightcap_progression.cpp'
def function(source, signature):
 start=source.index(signature); opening=source.index('{',start); depth=1; end=opening+1
 while depth:
  if source[end]=='{': depth+=1
  if source[end]=='}': depth-=1
  end+=1
 return source[start:end]
def emit(folder):
 source=SOURCE.read_text(); task=(ROOT/'server-mods/code/zone/task_client_state.cpp').read_text()
 assert 'activityid=-1' in source and 'credentials.size()>=4096' in source
 assert '!NightcapPersonalEra::IsUnlockTask(client_task.task_id) && RuleB(TasksSystem, KeepOneRecordPerCompletedTask)' in task
 for method in ['CompleteTask(Client *c, uint32 task_id)','RecordCompletedTaskFromLedger(Client *client, int task_id, int completed_time)','SharedTaskIncrementDoneCount(']:
  body=function(task,'ClientTaskState::'+method)
  assert 'if (NightcapPersonalEra::IsUnlockTask(task_id)) { return' in body
 increment=function(task,'int ClientTaskState::IncrementDoneCount(')
 assert increment.index('ConsumeIncrement')<increment.index('done_count += count')<increment.index('EVENT_TASK_UPDATE')
 attack=(ROOT/'server-mods/code/zone/attack.cpp').read_text()
 assert attack.index('const bool hunt_owned')<attack.index('BuffFadeAll();',attack.index('const bool hunt_owned'))<attack.index('NightcapProgression::RecordKill(')
 signatures=['bool Player(', 'bool Near(', 'int Earned(', 'int Activity(', 'int FinalHailActivity(', 'bool CompletedBefore(', 'void Invalidate(', 'int EffectiveEra(', 'int LevelCap(', 'bool AllowsSpell(', 'bool AllowsAA(', 'bool ConsumeIncrement(', 'bool ValidTask(', 'bool Eligible(', 'bool AtChronicler(', 'bool ValidFinalHail(', 'int IncrementFinalHail(', 'bool PrivateProof(', 'void RecordKill(']
 code=STUB+source[source.index('struct ScopedPermit {'):source.index('bool Player(')]+'\n'.join(function(source,s) for s in signatures)+TEST
 folder.mkdir(parents=True,exist_ok=True)
 (folder/'test.cpp').write_text(code)
 (folder/'kunark_classes.h').write_bytes((ROOT/'server-mods/code/common/kunark_classes.h').read_bytes())
 (folder/'velious_classes.h').write_bytes((ROOT/'server-mods/code/common/velious_classes.h').read_bytes())
 (folder/'personal_era_policy.h').write_bytes((ROOT/'server-mods/code/common/personal_era_policy.h').read_bytes())
STUB=r'''#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <map>
#include <string>
#include <vector>
#include <set>
#include "personal_era_policy.h"
#include "kunark_classes.h"
#include "velious_classes.h"
struct FakeState {
 int active=9840,done[6]={1,1,1,1,0,0};
 bool IsTaskActivityActive(int id,int i){return id==active && done[i]==0;}
 int GetTaskActivityDoneCountFromTaskID(int id,int i){return id==active ? done[i] : -1;}
} state;
struct Client;std::vector<Client*> party;int delivered=0;
struct Client { uint32_t id=1; bool connected=true,loaded=true,gm=false,dead=false; int admin=0,hp=10,level=50,spell_level=20; float x=0,y=0,z=0;
std::vector<uint8_t> GetMulticlassList(){return {1};} std::vector<Client*> GetPartyMembers(){return party;}void UpdateTaskActivity(int,int,int);bool HasTaskState(){return true;} FakeState *GetTaskState(){return &state;} int GetSpellMinLevel(uint32_t){return spell_level;} uint32_t CharacterID(){return id;} bool Connected(){return connected;} bool ClientDataLoaded(){return loaded;} bool GetGM(){return gm;} int Admin(){return admin;} bool IsDead(){return dead;} int GetHP(){return hp;} int GetLevel(){return level;} float GetX(){return x;} float GetY(){return y;} float GetZ(){return z;} };
struct NPC {std::map<std::string,std::string> vars;std::string GetEntityVariable(std::string k){return vars[k];}void SetEntityVariable(std::string k,std::string v){vars[k]=v;}uint32_t id=32040,spawn=6461;float x=0,y=0,z=0;bool IsNPC(){return true;} NPC* CastToNPC(){return this;} uint32_t GetNPCTypeID(){return id;}uint32_t GetSpawnPointID(){return spawn;}float GetX(){return x;}float GetY(){return y;}float GetZ(){return z;}};
struct Zone {uint32_t id=32,instance=0;int version=0;int GetInstanceVersion(){return version;}uint32_t GetZoneID(){return id;}uint32_t GetInstanceID(){return instance;}} zone_value; Zone *zone=&zone_value;
enum class TaskType {Quest,Shared}; enum class TaskActivityType {Kill,SpeakWith}; constexpr int METHODSINGLEID=0;
struct ActivityInformation {TaskActivityType activity_type=TaskActivityType::Kill;bool optional=false,has_area=false;int goal_count=1,req_activity_id=-1,zone_version=-1,step=0,goal_method=0,dz_switch_id=0;std::vector<int> zone_ids;std::string npc_match_list,item_id_list;};
struct TaskInformation {TaskType type=TaskType::Quest;bool repeatable=false;int duration=0,activity_count=5,min_level=50,max_level=0,cash_reward=0,experience_reward=0,faction_reward=0,reward_points=0;std::string reward_id_list;ActivityInformation activity_information[6];} task,velious;
struct TaskManager {static TaskManager *Instance(){static TaskManager m;return &m;}TaskInformation *GetTaskData(int id){return id==9840 ? &task : id==9841 ? &velious : nullptr;}};
struct TaskUpdateFilter {TaskActivityType type=TaskActivityType::SpeakWith;NPC *mob=nullptr;};
struct Rows {bool success;int count;bool Success(){return success;}int RowCount(){return count;}};
struct Database {bool success=true;int count=0,calls=0;Rows QueryDatabase(std::string query){assert(query.find("activityid=-1")!=std::string::npos || query.find("k.character_id={}")!=std::string::npos);++calls;return {success,count};}} database;
namespace Strings {std::string Escape(std::string s){return s;}}
namespace NightcapDungeon {struct Boss {uint32_t zone,spawn,npc,objective;};namespace Expeditions { constexpr Boss Objectives[]={{73,608,73057,8},{32,6461,32040,13},{102,16786,102112,4},{89,18439,89154,4},{105,12465,105153,4}}; }bool managed=true;std::string run="run-a";std::string RunID(){return run;}bool Managed(){return managed;}}
namespace fmt {template<class... T>std::string format(std::string text,T...){return text;}}
using Clock=std::chrono::steady_clock;
struct Credential{int earned=0;Clock::time_point checked{};};std::map<uint32_t,Credential> credentials;
struct Permit{uint32_t character=0;int task=0,activity=-1;};thread_local Permit permit;
int global_era=0, global_max=65;
#define RuleI(category,name) Rule_##category##_##name()
int Rule_Expansion_CurrentExpansion(){return global_era;}
int Rule_Character_MaxExpLevel(){return global_max;}
int Rule_Character_MaxLevel(){return global_max;}
'''
TEST=r'''
void Client::UpdateTaskActivity(int taskid,int activity,int count){if(ConsumeIncrement(this,taskid,activity,count)){assert(taskid==state.active);++delivered;state.done[activity]+=count;}}
int main(){
 Client c; NPC n; int id=0; assert(Player(&c));
 c.gm=true;assert(!Player(&c));c.gm=false;c.admin=1;assert(!Player(&c));c.admin=0;c.dead=true;assert(!Player(&c));c.dead=false;c.level=49;assert(!Player(&c));c.level=50;c.connected=false;assert(!Player(&c));c.connected=true;c.loaded=false;assert(!Player(&c));c.loaded=true;
 c.x=200;assert(Near(&c,&n));c.z=0.1f;assert(!Near(&c,&n));c.x=c.z=0;
 assert(Activity(&n,id)==0);n.spawn=0;assert(Activity(&n,id)==-1);n.spawn=6461;zone_value.id=73;assert(Activity(&n,id)==-1);n.id=73057;n.spawn=608;assert(Activity(&n,id)==1);
 zone_value.id=39;n.id=39138;n.spawn=9310000;assert(Activity(&n,id)==2);zone_value.instance=1;assert(Activity(&n,id)==-1);
 zone_value.id=186;n.id=76007;n.spawn=1996;assert(Activity(&n,id)==3);zone_value.instance=0;assert(Activity(&n,id)==-1);zone_value.id=76;assert(Activity(&n,id)==3);zone_value.id=72;n.id=72003;n.spawn=13816;assert(Activity(&n,id)==3);
 database.success=false;assert(!Earned(&c));assert(database.calls==1);assert(!Earned(&c));assert(database.calls==1);
 database.success=true;database.count=1;Invalidate(c.id);assert(Earned(&c));assert(database.calls==2);
 database.success=false;Invalidate(c.id);assert(Earned(&c));assert(database.calls==3);
 database.success=true;database.count=0;Invalidate(c.id);assert(!Earned(&c));database.count=1;Invalidate(c.id);assert(Earned(&c));database.success=false;
 global_era=0;assert(EffectiveEra(&c)==0);global_era=1;assert(EffectiveEra(&c)==1);global_era=99;assert(EffectiveEra(&c)==1);
 database.success=true;database.count=2;Invalidate(c.id);global_era=2;assert(EffectiveEra(&c)==2 && LevelCap(&c,65)==60);
 global_era=1;assert(EffectiveEra(&c)==1);global_era=0;assert(EffectiveEra(&c)==0);
 global_era=2;database.success=false;Invalidate(c.id);assert(EffectiveEra(&c)==2);
 Client other;other.id=9999;assert(EffectiveEra(&other)==0);credentials.erase(other.id);
 database.success=true;database.count=1;Invalidate(c.id);assert(EffectiveEra(&c)==1);
 assert(LevelCap(&c,65)==60);global_max=50;assert(LevelCap(&c,65)==50);global_era=0;global_max=40;assert(LevelCap(&c,65)==40);global_era=1;global_max=65;assert(LevelCap(&c,40)==40);c.gm=true;assert(LevelCap(&c,65)==65);c.gm=false;
 assert(!AllowsSpell(&c,999999));assert(!AllowsAA(&c,999999));assert(AllowsSpell(&c,NightcapPersonalEra::Spells[0].id));assert(AllowsAA(&c,NightcapPersonalEra::AARanks[0].id));
 c.spell_level=55;c.level=60;global_era=0;assert(!AllowsSpell(&c,NightcapPersonalEra::Spells[0].id));global_era=1;assert(!AllowsSpell(&c,NightcapPersonalEra::Spells[0].id));assert(AllowsSpell(&c,4499));c.spell_level=20;
 c.gm=true;assert(AllowsSpell(&c,999999));c.gm=false;
 assert(!ConsumeIncrement(&c,9840,0,1));permit={1,9840,0};assert(!ConsumeIncrement(&c,9840,1,1));assert(permit.character==0);permit={1,9840,0};assert(ConsumeIncrement(&c,9840,0,1));assert(!ConsumeIncrement(&c,9840,0,1));permit={2,9840,0};assert(!ConsumeIncrement(&c,9840,0,1));permit={1,9840,0};assert(!ConsumeIncrement(&c,9840,0,2));assert(ConsumeIncrement(&c,9500,0,1));
 const char *matches[]={"32040","73057","39138","76007|72003","999220"};std::vector<std::vector<int>> zones={{32},{73},{39},{72,76,186},{22}};
 for(int i=0;i<5;++i){auto &a=task.activity_information[i];a.npc_match_list=matches[i];a.zone_ids=zones[i];if(i==4){a.activity_type=TaskActivityType::SpeakWith;a.step=1;a.zone_version=0;}}
 assert(ValidTask(&task,9840));TaskInformation clone=task;assert(!ValidTask(&clone,9840));task.repeatable=true;assert(!ValidTask(&task,9840));task.repeatable=false;task.activity_information[0].optional=true;assert(!ValidTask(&task,9840));task.activity_information[0].optional=false;task.activity_information[3].npc_match_list="76007";assert(!ValidTask(&task,9840));task.activity_information[3].npc_match_list=matches[3];task.activity_information[4].zone_version=-1;assert(!ValidTask(&task,9840));task.activity_information[4].zone_version=0;
 zone_value.id=22;zone_value.instance=0;n.id=999220;n.spawn=3266022;TaskUpdateFilter f;f.mob=&n;assert(ValidFinalHail(&c,f,9840));n.spawn=0;assert(!ValidFinalHail(&c,f,9840));n.spawn=3266022;state.done[2]=0;assert(!ValidFinalHail(&c,f,9840));state.done[2]=1;zone_value.instance=1;assert(!ValidFinalHail(&c,f,9840));zone_value.instance=0;f.type=TaskActivityType::Kill;assert(!ValidFinalHail(&c,f,9840));
 zone_value.id=73;zone_value.instance=7;n.id=73057;n.spawn=608;n.vars.clear();assert(!PrivateProof(&c,&n));n.vars["nightcap:dungeon-death-committed"]="wrong";assert(!PrivateProof(&c,&n));n.vars["nightcap:dungeon-death-committed"]="run-a";database.success=true;database.count=1;assert(PrivateProof(&c,&n));database.count=0;assert(!PrivateProof(&c,&n));database.success=false;assert(!PrivateProof(&c,&n));database.success=true;database.count=1;NightcapDungeon::managed=false;assert(!PrivateProof(&c,&n));NightcapDungeon::managed=true;
 c.id=1;c.level=50;party={&c,&c};for(int &x:state.done){x=0;}delivered=0;RecordKill(&n,&c,true);assert(delivered==0);RecordKill(&n,&c,false);assert(delivered==1 && state.done[1]==1);RecordKill(&n,&c,false);assert(delivered==1);
 n.vars.clear();state.done[1]=0;database.count=0;RecordKill(&n,&c,false);assert(delivered==1);n.vars.clear();zone_value.instance=0;RecordKill(&n,&c,false);assert(delivered==2);n.vars.clear();state.done[1]=0;c.gm=true;RecordKill(&n,&c,false);assert(delivered==2);c.gm=false;n.vars.clear();c.x=201;RecordKill(&n,&c,false);assert(delivered==2);c.x=0;database.success=false;

 // A new task never inherits a Kunark permit, kill or final hail.
 velious=task; velious.min_level=60;
 const char *targets[]={"102112","89154","105153","86014|91093","108510","999220"};
 const std::vector<std::vector<int>> target_zones={{102},{89},{105},{86,91},{108},{22}};
 for(int i=0;i<6;++i){auto &a=velious.activity_information[i];a.npc_match_list=targets[i];a.zone_ids=target_zones[i];}
 velious.activity_information[4].activity_type=TaskActivityType::Kill;
 auto &hail=velious.activity_information[5];hail.activity_type=TaskActivityType::SpeakWith;hail.step=2;hail.zone_version=0;
 assert(!ValidTask(&velious,9841));velious.activity_count=6;
 auto &peak=velious.activity_information[4];
 peak.step=0;assert(!ValidTask(&velious,9841));peak.step=1;
 peak.zone_version=-1;assert(!ValidTask(&velious,9841));peak.zone_version=0;
 peak.npc_match_list="108048";assert(!ValidTask(&velious,9841));peak.npc_match_list=targets[4];
 hail.step=1;assert(!ValidTask(&velious,9841));hail.step=2;
 assert(ValidTask(&velious,9841) && !ValidTask(&task,9841) && !ValidTask(&velious,9840));
 velious.cash_reward=1;assert(!ValidTask(&velious,9841));velious.cash_reward=0;
 velious.min_level=50;assert(!ValidTask(&velious,9841));velious.min_level=60;
 permit={1,9840,0};assert(!ConsumeIncrement(&c,9841,0,1));
 c.id=1;c.level=60;database.success=true;database.count=0;Invalidate(c.id);global_era=2;
 assert(!Eligible(&c,9841));database.count=1;Invalidate(c.id);global_era=0;assert(!Eligible(&c,9841));
 global_era=1;c.level=59;assert(!Eligible(&c,9841));c.level=60;assert(Eligible(&c,9841));
 n.vars.clear();zone_value.id=89;n.id=89154;n.spawn=18439;delivered=0;
 for(auto &d:state.done){d=0;}RecordKill(&n,&c,false);assert(!delivered);
 state.active=9841;zone_value.instance=5;n.vars.clear();RecordKill(&n,&c,false);assert(!delivered);
 n.vars.clear();n.vars["nightcap:dungeon-death-committed"]="run-a";database.count=0;
 RecordKill(&n,&c,false);assert(!delivered);
 n.vars.erase("nightcap:progression-death");database.count=1;RecordKill(&n,&c,false);assert(delivered==1 && state.done[1]==1);
 zone_value.instance=0;state.done[1]=0;delivered=0;
 const uint32_t places[][3]={{102,102112,16786},{89,89154,18439},{105,105153,12465},{86,86014,12829},{91,91093,18606}};
 for(int i=0;i<5;++i){
  zone_value.id=places[i][0];n.id=places[i][1];n.spawn=places[i][2];n.vars.clear();
  int objective=std::min(i,3);assert(Activity(&n,id)==objective && id==9841);
  ++n.spawn;assert(Activity(&n,id)==-1);--n.spawn;
  if(i>=3){zone_value.instance=8;assert(Activity(&n,id)==-1);zone_value.instance=0;}
  zone_value.version=1;RecordKill(&n,&c,false);assert(n.vars["nightcap:progression-death"].empty());zone_value.version=0;
  RecordKill(&n,&c,false);RecordKill(&n,&c,false);assert(delivered==objective+1 && state.done[objective]==1);
 }
 zone_value.id=22;n.id=999220;n.spawn=3266022;f.type=TaskActivityType::SpeakWith;
 assert(!ValidFinalHail(&c,f,9841) && !IncrementFinalHail(&c,&velious,9841,5,1,f));
 assert(delivered==4 && !state.done[4] && !state.done[5]);
 zone_value.id=108;n.id=108510;n.spawn=58800;
 assert(Activity(&n,id)==4 && id==9841);
 // Even when the fake task state reports an active row, no early or banked credit.
 for(int missing=0;missing<4;++missing) {
  n.vars.clear();state.done[missing]=0;RecordKill(&n,&c,false);state.done[missing]=1;
  RecordKill(&n,&c,false);assert(delivered==4 && !state.done[4]);
 }
 n.vars.clear();n.vars["nightcap:dungeon-death-committed"]="run-a";
 zone_value.instance=77;assert(Activity(&n,id)==-1);RecordKill(&n,&c,false);zone_value.instance=0;
 zone_value.version=1;assert(Activity(&n,id)==-1);zone_value.version=0;
 n.spawn=58801;assert(Activity(&n,id)==-1);n.spawn=58800;
 n.id=108048;assert(Activity(&n,id)==-1);n.id=108510;
 zone_value.id=89;assert(Activity(&n,id)==-1);zone_value.id=108;
 n.vars.clear();c.dead=true;RecordKill(&n,&c,false);c.dead=false;
 n.vars.clear();c.x=201;RecordKill(&n,&c,false);c.x=0;
 n.vars.clear();RecordKill(&n,&c,true);assert(delivered==4 && !state.done[4]);
 RecordKill(&n,&c,false);RecordKill(&n,&c,false);assert(delivered==5 && state.done[4]==1 && !state.done[5]);
 zone_value.id=22;n.id=999220;n.spawn=3266022;
 assert(ValidFinalHail(&c,f,9841) && !ValidFinalHail(&c,f,9840));
 n.spawn=1;assert(!AtChronicler(&c,&n,9841));n.spawn=3266022;
 c.level=59;assert(!ValidFinalHail(&c,f,9841));c.level=60;
 state.done[1]=0;assert(!IncrementFinalHail(&c,&velious,9841,5,1,f));state.done[1]=1;
 assert(!IncrementFinalHail(&c,&velious,9841,4,1,f));
 assert(IncrementFinalHail(&c,&velious,9841,5,1,f)==1 && state.done[5]==1 && delivered==6);
 database.success=false;
 for(uint32_t i=2;i<4200;++i){c.id=i;assert(!Earned(&c));}assert(credentials.size()==4096);
 return 0;
}
'''
class SourceBindings(unittest.TestCase):
 def test_actual_sources(self):
  with tempfile.TemporaryDirectory() as folder: emit(Path(folder))

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--emit',type=Path,required=True);emit(parser.parse_args().emit)
