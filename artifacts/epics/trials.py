exec(open('artifacts/epics/forge.py').read().split("if __name__")[0])
p=zone/'perl_client.cpp'
edit(p,'#include "zone/dungeon_service.h"\n','')
edit(p,'#include "common/rulesys.h"','#include "common/rulesys.h"\n#include "zone/dungeon_service.h"')
p=code/'common/kunark_epics.h'
s=p.read_text()
p.write_text(s[:-2]+"""
// Public spawns only. No edits to shared loot tables or global expansion access.
// last is inclusive. The classic Reeking Skunk starts spawning at era 3.
struct Trial {
	int last;
	uint32_t zone, spawn, npc, table, item;
	int chance;
};
inline constexpr Trial Trials[] = {
	{2, 32, 6403, 32022, 1114, 4393, 100}, // King Tranix, Copper Medal
	{2, 90, 3265703, 90000, 110836, 9052, 30}, // black reaver, ore
	{2, 102, 16672, 102103, 345, 9053, 100}, // warlord, Gem of the Void
	{2, 102, 16673, 102103, 345, 9053, 100},
	{2, 66, 9910, 66159, 1926, 9054, 100}, // froglok king, padding
	{1, 86, 12887, 86044, 1676, 60207, 25}, // ravishing drolvarg, paw
	{2, 94, 13578, 94012, 103947, 60208, 20}, // raging gorilla, gland
	{2, 94, 13579, 94012, 103947, 60208, 20},
	{2, 94, 13580, 94012, 103947, 60208, 20},
};

template <typename Roll>
inline uint32_t TrialItem(int era, uint32_t zone, uint32_t instance, int version,
	uint32_t spawn, uint32_t npc, uint32_t table, Roll roll)
{
	if (era < 1 || instance || version) { return 0; }
	for (const auto &r : Trials) {
		if (era <= r.last && zone == r.zone && spawn == r.spawn && npc == r.npc && table == r.table) {
			return roll() <= r.chance ? r.item : 0;
		}
	}
	return 0;
}
}
""")
p=zone/'spawn2.cpp'
edit(p,'#include "common/kunark_rewards.h"','#include "common/kunark_rewards.h"\n#include "common/kunark_epics.h"')
edit(p,'			if (reward) { npc->AddItem(reward, 1, false); }','''			if (reward) { npc->AddItem(reward, 1, false); }
			const auto trial = KunarkEpics::TrialItem(
				era, zone->GetZoneID(), zone->GetInstanceID(), zone->GetInstanceVersion(),
				npc->GetSpawnPointID(), npc->GetNPCTypeID(), npc->GetLoottableID(),
				[] { return zone->random.Int(1, 100); });
			if (trial) { npc->AddItem(trial, 1, false); }''')
