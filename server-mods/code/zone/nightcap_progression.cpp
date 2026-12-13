#include "nightcap_progression.h"
#include "common/personal_era_policy.h"
#include "common/kunark_classes.h"
#include "common/dungeon_catalog.h"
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
struct Credential { bool earned=false; Clock::time_point checked{}; };
std::map<uint32_t, Credential> credentials;
struct Permit { uint32_t character=0; int activity=-1; };
thread_local Permit permit;
struct ScopedPermit {
	Permit previous;
	ScopedPermit(uint32_t character, int activity) : previous(permit) { permit={character,activity}; }
	~ScopedPermit() { permit=previous; }
};
bool Player(Client *c) {
	return c && c->CharacterID() && c->Connected() && c->ClientDataLoaded() &&
		!c->GetGM() && c->Admin()==0 && !c->IsDead() && c->GetHP()>0 && c->GetLevel()>=50;
}
bool Near(Client *c, NPC *n) {
	const auto dx=c->GetX()-n->GetX(), dy=c->GetY()-n->GetY(), dz=c->GetZ()-n->GetZ();
	return dx*dx+dy*dy+dz*dz<=40000.0f;
}
bool Earned(Client *c) {
	if (!c || !c->CharacterID()) { return false; }
	const auto id=c->CharacterID(); const auto now=Clock::now();
	auto it=credentials.find(id);
	if (it!=credentials.end() && now-it->second.checked<std::chrono::seconds(30)) { return it->second.earned; }
	bool proven=it!=credentials.end() && it->second.earned;
	auto rows=database.QueryDatabase(fmt::format("SELECT 1 FROM completed_tasks WHERE charid={} AND taskid={} AND activityid=-1 LIMIT 1",id,NightcapPersonalEra::UnlockTaskId));
	if (rows.Success()) { proven=rows.RowCount()==1; }
	if (it==credentials.end() && credentials.size()>=4096) {
		auto oldest=std::min_element(credentials.begin(),credentials.end(),[](const auto &a,const auto &b){return a.second.checked<b.second.checked;});
		credentials.erase(oldest);
	}
	credentials[id]={proven,now}; return proven;
}
int Activity(NPC *n) {
	if (!n || !zone) { return -1; }
	const auto z=zone->GetZoneID(), id=n->GetNPCTypeID(), spawn=n->GetSpawnPointID();
	if (z==32 && id==32040 && spawn==6461) { return 0; }
	if (z==73 && id==73057 && spawn==608) { return 1; }
	if (z==39 && id==39138 && spawn==9310000 && zone->GetInstanceID()==0) { return 2; }
	if ((z==76 || (z==186 && zone->GetInstanceID()!=0)) && id==76007 && spawn==1996) { return 3; }
	if (z==72 && id==72003 && spawn==13816) { return 3; }
	return -1;
}
bool PrivateProof(Client *c, NPC *n) {
	const auto run=n->GetEntityVariable("nightcap:dungeon-death-committed");
	if (run.empty() || run!=NightcapDungeon::RunID() || !NightcapDungeon::Managed()) { return false; }
	const NightcapDungeon::Boss *boss=nullptr;
	for (const auto &b : NightcapDungeon::Bosses) {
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
	return NightcapPersonalEra::EffectiveEra(RuleI(Expansion,CurrentExpansion),NightcapPersonalEra::EarnedEra(Earned(c)));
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
	return cap > 50 && NightcapKunark::Allows(id, c->GetMulticlassList(), cap);
}
bool AllowsAA(Client *c, int id) { const int required=NightcapPersonalEra::RequiredAAEra(id); return c && (c->GetGM() || (required>=0 && required<=EffectiveEra(c))); }
bool EvacuateIfLocked(Client *c) {
	if (!c || !zone || c->GetGM() || c->Admin()>=RuleI(GM,MinStatusToZoneAnywhere)) { return false; }
	auto z=ZoneStore::Instance()->GetZoneWithFallback(zone->GetZoneID(),zone->GetInstanceVersion());
	if (!z || z->bypass_expansion_check || z->expansion<=EffectiveEra(c)) { return false; }
	c->MovePC(22,0,0,0,0,0,1,ZoneToSafeCoords); return true;
}
bool ValidTask(const TaskInformation *t) {
	if (!t || t!=TaskManager::Instance()->GetTaskData(NightcapPersonalEra::UnlockTaskId) || t->duration || t->type!=TaskType::Quest || t->repeatable || t->activity_count!=5 || t->min_level!=50 || t->max_level!=0 ||
		t->cash_reward || t->experience_reward || t->faction_reward || t->reward_points || !t->reward_id_list.empty()) { return false; }
	const char *matches[]={"32040","73057","39138","76007|72003","999220"};
	const std::vector<std::vector<int>> zones={{32},{73},{39},{72,76,186},{22}};
	for (int i=0;i<5;++i) {
		const auto &a=t->activity_information[i];
		if (a.activity_type!=(i==4 ? TaskActivityType::SpeakWith : TaskActivityType::Kill) || a.optional || a.goal_count!=1 ||
			a.req_activity_id!=-1 || a.zone_ids!=zones[i] || a.zone_version!=(i==4 ? 0 : -1) ||
			a.step!=(i==4 ? 1 : 0) || a.goal_method!=METHODSINGLEID || a.npc_match_list!=matches[i] || a.has_area || a.dz_switch_id || !a.item_id_list.empty()) { return false; }
	}
	return true;
}
bool ValidFinalHail(Client *c, const TaskUpdateFilter &f) {
	if (!Player(c) || !zone || zone->GetZoneID()!=22 || zone->GetInstanceID()!=0 || zone->GetInstanceVersion()!=0 ||
		f.type!=TaskActivityType::SpeakWith || !f.mob || !f.mob->IsNPC() || f.mob->GetNPCTypeID()!=999220) { return false; }
	if (f.mob->CastToNPC()->GetSpawnPointID()!=3266022 || !Near(c,f.mob->CastToNPC()) || !c->HasTaskState()) { return false; }
	for (int i=0;i<4;++i) { if (c->GetTaskState()->GetTaskActivityDoneCountFromTaskID(NightcapPersonalEra::UnlockTaskId,i)!=1) { return false; } }
	return true;
}
bool ConsumeIncrement(Client *c, int task, int activity, int count) {
	if (task!=NightcapPersonalEra::UnlockTaskId) { return true; }
	const bool valid=c && permit.character==c->CharacterID() && permit.activity==activity && count==1;
	permit={}; return valid;
}
int IncrementFinalHail(Client *c, const TaskInformation *t, int slot, int activity, int count, const TaskUpdateFilter &f) {
	if (activity!=4 || count!=1 || !ValidTask(t) || !ValidFinalHail(c,f)) { return 0; }
	ScopedPermit permission(c->CharacterID(),4);
	(void)slot;
	c->UpdateTaskActivity(NightcapPersonalEra::UnlockTaskId,activity,count);
	return permit.character==0 ? 1 : 0;
}
void RecordKill(NPC *n, Client *credit, bool excluded) {
	if (!n || !credit || excluded || !zone || !n->GetEntityVariable("nightcap:progression-death").empty()) { return; }
	const auto activity=Activity(n); if (activity<0) { return; }
	if (zone->GetInstanceID()==0 && zone->GetInstanceVersion()!=0) { return; }
	const auto task=TaskManager::Instance()->GetTaskData(NightcapPersonalEra::UnlockTaskId);
	if (!ValidTask(task)) { return; }
	n->SetEntityVariable("nightcap:progression-death","1");
	std::set<uint32_t> seen;
	for (auto c : credit->GetPartyMembers()) {
		if (!Player(c) || !Near(c,n) || !c->HasTaskState() || !seen.insert(c->CharacterID()).second ||
			!c->GetTaskState()->IsTaskActivityActive(NightcapPersonalEra::UnlockTaskId,activity)) { continue; }
		if (zone->GetInstanceID()!=0 && !PrivateProof(c,n)) { continue; }
		ScopedPermit permission(c->CharacterID(),activity);
		c->UpdateTaskActivity(NightcapPersonalEra::UnlockTaskId,activity,1);
	}
}
}
