#pragma once
#include <cstdint>
#include "kunark_dragon_loot.h"

namespace NightcapKunark {
// Dedicated one-item pools only. Matching all four IDs avoids changing
// scripted copies, shared tables in other zones and ordinary equipment.
struct SinglePool {
	uint32_t zone, npc, table, pool;
};

inline constexpr SinglePool SinglePools[] = {
	{102, 102112, 1128, 990100}, {89, 89154, 331, 990101}, {91, 91093, 4475, 990102},
	{108, 108509, 87652, 990103}, {108, 108510, 87653, 990104},
	{108, 108511, 87654, 990105}, {108, 108512, 87655, 990106},
	{108, 108513, 87656, 990107}, {108, 108517, 87657, 990108},
	// Trakanon, Skargus, Greenmist, Singed Scroll and cudgel components.
	{89, 89154, 331, 766}, {81, 81126, 13492, 22260},
	{103, 103215, 1015, 2053}, {105, 105153, 1016, 90787},
	{103, 103056, 1035, 22276}, {102, 102112, 1128, 2295},
	{88, 88073, 2014, 3844}, {83, 83073, 7703, 13789},
	// Optional key components.
	{85, 85062, 2625, 4909}, {95, 95000, 2740, 5203}, {95, 95004, 4755, 9130},
	{95, 95180, 12319, 20226}, {84, 84256, 12329, 20256}, {85, 85180, 12330, 20257},
	{86, 86152, 12331, 20258}, {102, 102106, 12332, 20259}
};

inline bool SingleRoll(int era, uint32_t zone_id, uint32_t instance, int version,
	bool global, uint32_t npc, uint32_t table, uint32_t pool)
{
	if (era < 1 || global || version) {
		return false;
	}
	if (DragonQuestPool(zone_id, npc, table, pool)) {
		return true;
	}
	if (instance && !Trakanon(zone_id, npc, table)) {
		return false;
	}
	for (const auto &s : SinglePools) {
		if (npc == s.npc && pool == s.pool && table == s.table && zone_id == s.zone) {
			return true;
		}
	}
	return false;
}
}
