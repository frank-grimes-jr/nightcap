#include "nightcap_progression.h"
#include "velious_kael.h"
#include "common/personal_era_policy.h"
#include "common/kunark_classes.h"
#include "common/velious_classes.h"
#include "common/dungeon_catalog.h"
#include "kunark_expeditions.h"
#include "common/rulesys.h"
#include "common/zone_store.h"
#include "client.h"
#include "npc.h"
#include "task_manager.h"
#include "task_client_state.h"
#include "dungeon_service.h"
#include "zone.h"
#include "zonedb.h"
#include <algorithm>
#include <chrono>
#include <map>
#include <set>

namespace NightcapProgression {
namespace {
using Clock = std::chrono::steady_clock;
struct Credential { int earned=0; Clock::time_point checked{}; };
std::map<uint32_t, Credential> credentials;
struct Permit { uint32_t character=0; int task=0; int activity=-1; };
thread_local Permit permit;
struct ScopedPermit {
	Permit previous;
	ScopedPermit(uint32_t character, int task, int activity) : previous(permit) { permit={character,task,activity}; }
	~ScopedPermit() { permit=previous; }
};
bool Player(Client *c) {
	return c && c->CharacterID() && c->Connected() && c->ClientDataLoaded() &&
		!c->GetGM() && c->Admin()==0 && !c->IsDead() && c->GetHP()>0 && c->GetLevel()>=50;
}
bool Eligible(Client *c, int task_id) {
	if (!Player(c)) { return false; }
	if (task_id==NightcapPersonalEra::UnlockTaskId) { return true; }
	return task_id==NightcapPersonalEra::VeliousTaskId && c->GetLevel()>=60 && EffectiveEra(c)>=1;
}
bool Near(Client *c, NPC *n) {
	const auto dx=c->GetX()-n->GetX(), dy=c->GetY()-n->GetY(), dz=c->GetZ()-n->GetZ();
	return dx*dx+dy*dy+dz*dz<=40000.0f;
}
int Earned(Client *c) {
	if (!c || !c->CharacterID()) { return 0; }
	const auto id=c->CharacterID(); const auto now=Clock::now();
	auto it=credentials.find(id);
	if (it!=credentials.end() && now-it->second.checked<std::chrono::seconds(30)) { return it->second.earned; }
	int proven=it!=credentials.end() ? it->second.earned : 0;
	// Count distinct credentials in one snapshot. Duplicates, partial activities
	// and a Velious record without Kunark cannot advance the character.
	auto rows=database.QueryDatabase(fmt::format(
		"SELECT DISTINCT t.taskid FROM completed_tasks t WHERE t.charid={} AND t.activityid=-1 "
		"AND t.taskid IN ({},{}) AND EXISTS (SELECT 1 FROM completed_tasks k "
		"WHERE k.charid=t.charid AND k.taskid={} AND k.activityid=-1)",
		id,NightcapPersonalEra::UnlockTaskId,NightcapPersonalEra::VeliousTaskId,NightcapPersonalEra::UnlockTaskId));
	if (rows.Success()) { proven=static_cast<int>(rows.RowCount()); }
	if (it==credentials.end() && credentials.size()>=4096) {
		auto oldest=std::min_element(credentials.begin(),credentials.end(),[](const auto &a,const auto &b){return a.second.checked<b.second.checked;});
		credentials.erase(oldest);
	}
	credentials[id]={proven,now}; return proven;
}
int Activity(NPC *n, int &task_id) {
	if (!n || !zone) { return -1; }
	const auto z=zone->GetZoneID(), id=n->GetNPCTypeID(), spawn=n->GetSpawnPointID();
	task_id=NightcapPersonalEra::UnlockTaskId;
	if (z==32 && id==32040 && spawn==6461) { return 0; }
	if (z==73 && id==73057 && spawn==608) { return 1; }
	if (z==39 && id==39138 && spawn==9310000 && zone->GetInstanceID()==0) { return 2; }
	if ((z==76 || (z==186 && zone->GetInstanceID()!=0)) && id==76007 && spawn==1996) { return 3; }
	if (z==72 && id==72003 && spawn==13816) { return 3; }
	task_id=NightcapPersonalEra::VeliousTaskId;
	if (z==102 && id==102112 && spawn==16786) { return 0; }
	if (z==89 && id==89154 && spawn==18439) { return 1; }
	if (z==105 && id==105153 && spawn==12465) { return 2; }
	if (!zone->GetInstanceID() && ((z==86 && id==86014 && spawn==12829) ||
		(z==91 && id==91093 && spawn==18606))) { return 3; }
	// The original Peak is public. Never accept a private copy, even with a run receipt.
	if (z==108 && !zone->GetInstanceID() && !zone->GetInstanceVersion() &&
		id==108510 && spawn==58800) { return 4; }
	return -1;
}
int FinalHailActivity(int task_id) {
	return task_id==NightcapPersonalEra::VeliousTaskId ? 5 : 4;
}
bool CompletedBefore(Client *c, int task_id, int activity) {
	for (int i=0;i<activity;++i) {
		if (c->GetTaskState()->GetTaskActivityDoneCountFromTaskID(task_id,i)!=1) { return false; }
	}
	return true;
}
bool PrivateProof(Client *c, NPC *n) {
	const auto run=n->GetEntityVariable("nightcap:dungeon-death-committed");
	if (run.empty() || run!=NightcapDungeon::RunID() || !NightcapDungeon::Managed()) { return false; }
	const NightcapDungeon::Boss *boss=nullptr;
	for (const auto &b : NightcapDungeon::Expeditions::Objectives) {
		if (b.zone==zone->GetZoneID() && b.spawn==n->GetSpawnPointID() && b.npc==n->GetNPCTypeID()) { boss=&b; break; }
	}
	if (!boss) { return false; }
	auto rows=database.QueryDatabase(fmt::format(
		"SELECT 1 FROM nightcap_dungeon_kills k JOIN nightcap_dungeon_runs r ON r.run_id=k.run_id "
		"WHERE r.run_id='{}' AND r.instance_id={} AND r.zone_id={} AND r.mode=1 "
		"AND k.character_id={} AND k.boss_id={} LIMIT 1",Strings::Escape(run),zone->GetInstanceID(),zone->GetZoneID(),c->CharacterID(),boss->objective));
	return rows.Success() && rows.RowCount()==1;
}
}
void Invalidate(uint32_t id) {
	// Refresh after login/completion. Retain last proven state only while a read fails.
	auto it=credentials.find(id); if (it!=credentials.end()) { it->second.checked=Clock::time_point{}; }
}
int EffectiveEra(Client *c) {
	return NightcapPersonalEra::EffectiveEra(RuleI(Expansion,CurrentExpansion),Earned(c));
}
int LevelCap(Client *c, int existing) {
	if (c && c->GetGM()) { return existing; }
	int global=RuleI(Character,MaxExpLevel);
	if (global<=0) { global=RuleI(Character,MaxLevel); }
	return std::min({existing,global,NightcapPersonalEra::LevelCap(EffectiveEra(c))});
}
bool AllowsSpell(Client *c, uint32_t id) {
	if (!c) { return false; }
	if (c->GetGM()) { return true; }
	if (id > UINT16_MAX) { return false; }
	const int minimum = c->GetSpellMinLevel(id);
	const int cap = LevelCap(c, c->GetLevel());
	if (minimum > cap) { return false; }
	// Only a held Classic assignment can use the compatibility list. A shared
	// ID never grants a higher-level class permission by itself.
	if (minimum <= 50) { return NightcapPersonalEra::RequiredSpellEra(id) == 0; }
	if (cap <= 50) { return false; }
	const auto held = c->GetMulticlassList();
	return NightcapKunark::Allows(id, held, cap) ||
		(EffectiveEra(c) >= 2 && NightcapVelious::Allows(id, held, cap));
}
bool AllowsAA(Client *c, int id) { const int required=NightcapPersonalEra::RequiredAAEra(id); return c && (c->GetGM() || (required>=0 && required<=EffectiveEra(c))); }
bool EvacuateIfLocked(Client *c) {
	if (!c || !zone || c->GetGM() || c->Admin()>=RuleI(GM,MinStatusToZoneAnywhere)) { return false; }
	auto z=ZoneStore::Instance()->GetZoneWithFallback(zone->GetZoneID(),zone->GetInstanceVersion());
	if (VeliousKael::Stock(zone->GetZoneID(),zone->GetInstanceID())) {
		if (RuleI(Expansion,CurrentExpansion)==2 && EffectiveEra(c)>=2) { return false; }
	} else if (!z || z->bypass_expansion_check || z->expansion<=EffectiveEra(c)) { return false; }
	c->MovePC(22,0,0,0,0,0,1,ZoneToSafeCoords); return true;
}
bool ValidTask(const TaskInformation *t, int task_id) {
	const bool velious=task_id==NightcapPersonalEra::VeliousTaskId;
	const int hail=FinalHailActivity(task_id);
	if (!t || !NightcapPersonalEra::IsUnlockTask(task_id) || t!=TaskManager::Instance()->GetTaskData(task_id) ||
		t->duration || t->type!=TaskType::Quest || t->repeatable || t->activity_count!=hail+1 || t->min_level!=(velious ? 60 : 50) || t->max_level!=0 ||
		t->cash_reward || t->experience_reward || t->faction_reward || t->reward_points || !t->reward_id_list.empty()) { return false; }
	static const char *const kunark_matches[]={"32040","73057","39138","76007|72003","999220"};
	static const char *const velious_matches[]={"102112","89154","105153","86014|91093","108510","999220"};
	static const std::vector<std::vector<int>> kunark_zones={{32},{73},{39},{72,76,186},{22}};
	static const std::vector<std::vector<int>> velious_zones={{102},{89},{105},{86,91},{108},{22}};
	const auto matches=velious ? velious_matches : kunark_matches;
	const auto &zones=velious ? velious_zones : kunark_zones;
	for (int i=0;i<=hail;++i) {
		const auto &a=t->activity_information[i];
		// Both quests start with four parallel kills. Each later step is sequential.
		const int step=i<4 ? 0 : i-3;
		if (a.activity_type!=(i==hail ? TaskActivityType::SpeakWith : TaskActivityType::Kill) || a.optional || a.goal_count!=1 ||
			a.req_activity_id!=-1 || a.zone_ids!=zones[i] || a.zone_version!=(step ? 0 : -1) ||
			a.step!=step || a.goal_method!=METHODSINGLEID || a.npc_match_list!=matches[i] || a.has_area || a.dz_switch_id || !a.item_id_list.empty()) { return false; }
	}
	return true;
}
bool AtChronicler(Client *c, NPC *n, int task_id) {
	return n && zone && zone->GetZoneID()==22 && !zone->GetInstanceID() && !zone->GetInstanceVersion() &&
		n->GetNPCTypeID()==999220 && n->GetSpawnPointID()==3266022 && Eligible(c,task_id) && Near(c,n);
}
bool ValidFinalHail(Client *c, const TaskUpdateFilter &f, int task_id) {
	if (f.type!=TaskActivityType::SpeakWith || !f.mob || !f.mob->IsNPC() ||
		!AtChronicler(c,f.mob->CastToNPC(),task_id) || !c->HasTaskState()) { return false; }
	return CompletedBefore(c,task_id,FinalHailActivity(task_id));
}
bool ConsumeIncrement(Client *c, int task, int activity, int count) {
	if (!NightcapPersonalEra::IsUnlockTask(task)) { return true; }
	const bool valid=c && permit.character==c->CharacterID() && permit.task==task && permit.activity==activity && count==1;
	permit={}; return valid;
}
int IncrementFinalHail(Client *c, const TaskInformation *t, int task_id, int activity, int count, const TaskUpdateFilter &f) {
	if (activity!=FinalHailActivity(task_id) || count!=1 || !ValidTask(t,task_id) || !ValidFinalHail(c,f,task_id)) { return 0; }
	ScopedPermit permission(c->CharacterID(),task_id,activity);
	c->UpdateTaskActivity(task_id,activity,count);
	return permit.character==0 ? 1 : 0;
}
void RecordKill(NPC *n, Client *credit, bool excluded) {
	if (!n || !credit || excluded || !zone || !n->GetEntityVariable("nightcap:progression-death").empty()) { return; }
	int task_id=0;
	const auto activity=Activity(n,task_id); if (activity<0) { return; }
	if (zone->GetInstanceID()==0 && zone->GetInstanceVersion()!=0) { return; }
	const auto task=TaskManager::Instance()->GetTaskData(task_id);
	if (!ValidTask(task,task_id)) { return; }
	n->SetEntityVariable("nightcap:progression-death","1");
	std::set<uint32_t> seen;
	for (auto c : credit->GetPartyMembers()) {
		if (!Eligible(c,task_id) || !Near(c,n) || !c->HasTaskState() || !seen.insert(c->CharacterID()).second ||
			!c->GetTaskState()->IsTaskActivityActive(task_id,activity)) { continue; }
		if (activity==4 && !CompletedBefore(c,task_id,activity)) { continue; }
		if (zone->GetInstanceID()!=0 && !PrivateProof(c,n)) { continue; }
		ScopedPermit permission(c->CharacterID(),task_id,activity);
		c->UpdateTaskActivity(task_id,activity,1);
	}
}
}
