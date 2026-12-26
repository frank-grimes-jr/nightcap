"""Execute native history/save/retry/permit excerpts with controlled collaborators.

This isolates the affected task logic; it is not a live DB or full zone test.
The history writer and RecordCompletedTask bodies are extracted unchanged.
"""
import unittest
from test_gameplay_policies import ZONE, function
import test_multiclass_spell_access


def native_fixture():
    task = (ZONE / 'task_client_state.cpp').read_text(encoding='utf-8')
    manager = (ZONE / 'task_manager.cpp').read_text(encoding='utf-8')
    progression = (ZONE / 'nightcap_progression.cpp').read_text(encoding='utf-8')
    record = function(task, 'void ClientTaskState::RecordCompletedTask(')
    save = function(manager, 'bool TaskManager::SaveClientState(')
    # The preceding active-checkpoint writer is a collaborator of this test.
    save_tail = save[save.index('\tif (!RuleB(TaskSystem, RecordCompletedTasks)'):]
    retry = function(task, '\t\tif (NightcapPersonalEra::IsUnlockTask(client_task.task_id))')
    guard = function(task, '\tif (NightcapPersonalEra::IsUnlockTask(info->task_id) &&')
    final_start = task.index('\t\tif (task_complete && ((info->task_id>=9500')
    final_gate = task[final_start:task.index('\t\t// shared tasks only send update messages', final_start)]
    consume = function(progression, 'bool ConsumeIncrement(')
    protected = '\tif (NightcapPersonalEra::IsUnlockTask('
    complete_gate = function(task[task.index('bool ClientTaskState::CompleteTask('):], protected)
    ledger_gate = function(task[task.index('bool ClientTaskState::RecordCompletedTaskFromLedger('):], protected)
    shared_gate = function(task[task.index('void ClientTaskState::SharedTaskIncrementDoneCount('):], protected)
    sync_gate = function(task[task.index('void ClientTaskState::SyncSharedTaskZoneClientDoneCountState('):], protected)
    return STUB + '\nnamespace NightcapProgression {\n' + consume + '\n}\n' + record + '''
bool TaskManager::SaveClientState(Client *client, ClientTaskState *cts) {
 bool saved=checkpoint_success,completed_saved=true; int character_id=client->CharacterID();
 constexpr const char *ERR_MYSQLERROR="error";
''' + save_tail + '''
int ClientTaskState::Retry(Client *client, const Filter &filter) {
 for (const auto &client_task : m_active_tasks) {
  const auto task=TaskManager::Instance()->GetTaskData(client_task.task_id);
''' + retry + '''
 }
 return 0;
}
int ClientTaskState::Increment(Client *client, int activity_id,int count,bool recurse) {
 auto info=&active; auto task_data=TaskManager::Instance()->GetTaskData(info->task_id);
''' + guard + '''
 // Instrumentation represents the mutation/callback reached after the native guard.
 ++mutations;
 if(recurse) Increment(client,activity_id,count,false);
 return count;
}
int ClientTaskState::Finalize(Client *client,int count,bool task_complete) {
 auto info=&active;
''' + final_gate + '''
 ++completion_callbacks;
 return count;
}
bool direct_complete(int task_id) {
''' + complete_gate + '''
 return true;
}
bool direct_ledger(int task_id) {
''' + ledger_gate + '''
 return true;
}
void direct_shared(int task_id,int &writes) {
''' + shared_gate + '''
 ++writes;
}
void direct_sync(Client *p_client,int &writes) {
''' + sync_gate + '''
 ++writes;
}
'''


STUB = r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <set>
#include <string>
#include <vector>
#include "personal_era_policy.h"
using uint32_t=std::uint32_t;
enum class TaskType { Quest, Shared };
enum { ActivityCompleted=2 };
struct Activity { int activity_state=ActivityCompleted; bool optional=false; };
struct TaskInformation { TaskType type=TaskType::Quest; int activity_count=5; Activity activity_information[6]; } task_definition;
struct ClientTaskInformation {int task_id=9840,slot=3;Activity activity[6];};
struct CompletedTaskInformation {int task_id=0,completed_time=0;bool activity_done[6]={};};
bool record_enabled=true,keep_one=true,optional_enabled=false,checkpoint_success=true;
#define RuleB(category,name) Rule_##name()
bool Rule_RecordCompletedTasks(){return record_enabled;}
bool Rule_KeepOneRecordPerCompletedTask(){return keep_one;}
bool Rule_RecordCompletedOptionalActivities(){return optional_enabled;}
#define LogTasksDetail(...) ((void)0)
#define LogError(...) ((void)0)
struct Result {bool success;bool Success(){return success;}std::string ErrorMessage(){return "injected";}};
struct Database {
 bool success=true;int writes=0;std::set<int> completed;
 Result QueryDatabase(const std::string &query,bool) {
  ++writes;int character=0,time=0,task=0,activity=0;
  auto start=query.find("VALUES (");assert(start!=std::string::npos);
  assert(std::sscanf(query.c_str()+start,"VALUES (%d, %d, %d, %d)",&character,&time,&task,&activity)==4);
  assert(character==7);
  if(success && activity==-1) completed.insert(task);
  return {success};
 }
} database;
std::string StringFormat(const char* format,int a,int b,int c,int d) {
 char text[512];std::snprintf(text,sizeof(text),format,a,b,c,d);return text;
}
namespace Chat {enum {Yellow};}
struct Client {int cancelled=0,messages=0,shared=9840;uint32_t CharacterID(){return 7;}
 int GetSharedTaskId(){return shared;}
 void Message(int,const char*){++messages;}
 void CancelTask(int slot,TaskType){assert(slot==3);++cancelled;}
};
namespace NightcapTitles {void RequestCheck(Client*){}}
struct Filter {bool valid=true;};
struct ClientTaskState;
struct TaskManager {
 static TaskManager* Instance(){static TaskManager manager;return &manager;}
 const TaskInformation *GetTaskData(int){return &task_definition;}
 bool SaveClientState(Client*,ClientTaskState*);
};
namespace NightcapProgression {
 struct Permit {uint32_t character=0;int task=0,activity=-1;};thread_local Permit permit;
 struct ScopedPermit {Permit previous;ScopedPermit(uint32_t c,int a,int task=9840):previous(permit){permit={c,task,a};}~ScopedPermit(){permit=previous;}};
 int invalidations=0;bool valid_task=true;
 bool ValidTask(const TaskInformation*,int){return valid_task;}
 bool ValidFinalHail(Client*,const Filter&filter,int){return filter.valid;}
 void Invalidate(uint32_t){++invalidations;}
 bool ConsumeIncrement(Client*,int,int,int);
}
struct ClientTaskState {
 std::vector<CompletedTaskInformation> m_completed_tasks;
 unsigned m_last_completed_task_loaded=0;
 std::vector<ClientTaskInformation> m_active_tasks{{}};
 ClientTaskInformation active;
 int deletes=0,final_done=1,mutations=0,completion_callbacks=0;
 void DeleteCompletedTaskFromDatabase(uint32_t,int id){++deletes;database.completed.erase(id);}
 void RecordCompletedTask(uint32_t,const TaskInformation&,const ClientTaskInformation&);
 int GetTaskActivityDoneCountFromTaskID(int task, int activity){
  assert(activity==(task==9841 ? 5 : 4)); return final_done;
 }
 int Retry(Client*,const Filter&);
 int Increment(Client*,int,int,bool=false);
 int Finalize(Client*,int,bool);
};
'''


class PersonalEraPersistence(unittest.TestCase):
    compile_and_run = test_multiclass_spell_access.SpellAccess.compile_and_run

    def test_velious_checkpoint_history_and_cross_task_guards(self):
        self.compile_and_run(native_fixture() + r'''
int main(){
 Client c; ClientTaskState s;
 s.active.task_id=9841; s.m_active_tasks[0].task_id=9841;
 task_definition.activity_count=6;
 s.final_done=0;assert(s.Retry(&c,Filter{})==0 && c.cancelled==0 && !database.writes);
 s.final_done=1;
 database.completed.insert(9840);
 { NightcapProgression::ScopedPermit wrong_task(7,0,9840);assert(s.Increment(&c,0,1)==0); }
 { NightcapProgression::ScopedPermit right_task(7,0,9841);assert(s.Increment(&c,0,1,true)==1); }
 assert(s.mutations==1 && !direct_complete(9841) && !direct_ledger(9841));
 int writes=0; c.shared=9841; direct_shared(9841,writes); direct_sync(&c,writes); assert(writes==0);
 s.RecordCompletedTask(7,task_definition,s.active);
 database.success=false; s.Finalize(&c,1,true);
 assert(database.completed.count(9841)==0 && s.completion_callbacks==0 && c.cancelled==0);
 database.success=true;assert(s.Retry(&c,Filter{false})==0);
 assert(s.Retry(&c,Filter{})==1 && c.cancelled==1 && NightcapProgression::invalidations==1);
 assert(database.completed.count(9841)==1 && database.completed.count(9840)==1 && s.deletes==0);
 s.RecordCompletedTask(7,task_definition,s.active); assert(s.deletes==0);
}
''')

    def test_completion_callback_waits_for_save(self):
        self.compile_and_run(native_fixture() + r'''
int main(){
 Client c;ClientTaskState s;s.RecordCompletedTask(7,task_definition,s.active);
 database.success=false;assert(s.Finalize(&c,1,true)==1);
 assert(s.completion_callbacks==0 && database.completed.empty());
 assert(NightcapProgression::invalidations==0 && c.messages==1);
 database.success=true;assert(s.Finalize(&c,1,true)==1);
 assert(s.completion_callbacks==1 && database.completed.count(9840)==1);
 assert(NightcapProgression::invalidations==1);
 ClientTaskState campaign;campaign.active.task_id=9501;
 campaign.RecordCompletedTask(7,task_definition,campaign.active);
 database.success=false;campaign.Finalize(&c,1,true);assert(campaign.completion_callbacks==0);
 ClientTaskState ordinary;ordinary.active.task_id=9000;
 ordinary.Finalize(&c,1,true);assert(ordinary.completion_callbacks==1);
}
''')

    def test_durable_history_failure_retry_and_reload(self):
        self.compile_and_run(native_fixture() + r'''
int main(){
 Client c;ClientTaskState s;
 s.RecordCompletedTask(7,task_definition,s.active);
 assert(s.m_completed_tasks.size()==1 && database.completed.empty());
 database.success=false;
 assert(!TaskManager::Instance()->SaveClientState(&c,&s));
 assert(s.m_last_completed_task_loaded==0 && database.completed.empty());
 assert(s.Retry(&c,Filter{})==0 && c.cancelled==0);
 database.success=true;
 assert(s.Retry(&c,Filter{false})==0 && database.completed.empty());
 record_enabled=false;assert(s.Retry(&c,Filter{})==0 && database.completed.empty());
 record_enabled=true;assert(s.Retry(&c,Filter{})==1);
 assert(database.completed.count(9840)==1 && c.cancelled==1 && s.m_last_completed_task_loaded==1);
 auto writes=database.writes;
 assert(TaskManager::Instance()->SaveClientState(&c,&s));assert(database.writes==writes);
 // Reconstruct history plus a surviving active checkpoint, as the native loader does.
 ClientTaskState reloaded;reloaded.m_completed_tasks=s.m_completed_tasks;
 reloaded.m_last_completed_task_loaded=reloaded.m_completed_tasks.size();
 reloaded.RecordCompletedTask(7,task_definition,reloaded.active);
 assert(reloaded.deletes==0 && database.completed.count(9840)==1);
 database.success=false;assert(reloaded.Retry(&c,Filter{})==0);
 assert(database.completed.count(9840)==1 && c.cancelled==1);
 database.success=true;assert(reloaded.Retry(&c,Filter{})==1);
 assert(database.completed.count(9840)==1 && c.cancelled==2);
 // Active-row failure may coexist with successful durable history: retain checkpoint.
 ClientTaskState partial;partial.RecordCompletedTask(7,task_definition,partial.active);
 checkpoint_success=false;assert(partial.Retry(&c,Filter{})==0 && c.cancelled==2);
 checkpoint_success=true;assert(partial.Retry(&c,Filter{})==1 && c.cancelled==3);
 // Existing KeepOneRecord semantics remain unchanged for unrelated quests.
 ClientTaskState ordinary;ordinary.active.task_id=9501;
 ordinary.RecordCompletedTask(7,task_definition,ordinary.active);
 assert(TaskManager::Instance()->SaveClientState(&c,&ordinary));
 ordinary.RecordCompletedTask(7,task_definition,ordinary.active);
 assert(ordinary.deletes==1 && ordinary.m_completed_tasks.size()==1);
}
''')

    def test_one_use_callback_permit_and_direct_setters(self):
        self.compile_and_run(native_fixture() + r'''
int main(){
 Client c;ClientTaskState s;
 assert(s.Increment(&c,0,1)==0 && s.mutations==0);
 {
  NightcapProgression::ScopedPermit allowed(7,0);
  assert(s.Increment(&c,0,1,true)==1 && s.mutations==1);
  assert(s.Increment(&c,0,1)==0 && s.mutations==1);
 }
 assert(s.Increment(&c,0,1)==0);
 {NightcapProgression::ScopedPermit wrong(8,0);assert(s.Increment(&c,0,1)==0);}
 {NightcapProgression::ScopedPermit wrong(7,1);assert(s.Increment(&c,0,1)==0);}
 {NightcapProgression::ScopedPermit wrong(7,0);assert(s.Increment(&c,0,2)==0);}
 {NightcapProgression::ScopedPermit outer(7,0);
  {NightcapProgression::ScopedPermit inner(7,1);assert(s.Increment(&c,1,1,true)==1);}
  assert(s.Increment(&c,0,1,true)==1);
 }
 assert(s.mutations==3 && NightcapProgression::permit.character==0);
 assert(!direct_complete(9840) && !direct_ledger(9840));
 int writes=0;direct_shared(9840,writes);direct_sync(&c,writes);assert(writes==0);
 assert(direct_complete(9501) && direct_ledger(9501));
 direct_shared(9501,writes);c.shared=9501;direct_sync(&c,writes);assert(writes==2);
 s.active.task_id=9501;assert(s.Increment(&c,0,1,true)==1 && s.mutations==5);
}
''')


if __name__ == '__main__':
    unittest.main()
