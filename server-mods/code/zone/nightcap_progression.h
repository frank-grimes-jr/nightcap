#pragma once
#include <cstdint>
class Client;
class NPC;
struct TaskInformation;
struct TaskUpdateFilter;
namespace NightcapProgression {
int EffectiveEra(Client *client);
int LevelCap(Client *client, int existing_cap);
bool AllowsSpell(Client *client, uint32_t spell_id);
bool AllowsAA(Client *client, int rank_id);
void Invalidate(uint32_t character_id);
bool EvacuateIfLocked(Client *client);
bool ValidTask(const TaskInformation *task, int task_id);
bool AtChronicler(Client *client, NPC *npc, int task_id);
bool ValidFinalHail(Client *client, const TaskUpdateFilter &filter, int task_id);
int IncrementFinalHail(Client *client, const TaskInformation *task, int task_id, int activity, int count, const TaskUpdateFilter &filter);
bool ConsumeIncrement(Client *client, int task, int activity, int count);
void RecordKill(NPC *npc, Client *credit, bool excluded);
}
