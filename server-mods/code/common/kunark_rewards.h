#pragma once
#include <cstdint>
#include "kunark_dragon_loot.h"

namespace NightcapKunark {
// One independent bonus roll per stock spawn. Never displace a stock drop.
// Only Trakanon's original spawn also earns this roll inside Sebilis instances.
// The full tuple excludes scripted copies and shared tables.
struct Source {
	uint32_t zone, spawn, npc, table;
	uint32_t first, second;
	int chance_each;
};
inline constexpr Source Sources[] = {
	{90, 3265703, 90000, 110836, 59902, 7723, 10}, // City of Mist black reavers
	{90, 3265732, 90010, 110836, 59902, 7723, 10},
	{90, 3265773, 90012, 110836, 59902, 7723, 10},
	{90, 3265702, 90199, 110836, 59902, 7723, 10},
	{90, 3265733, 90199, 110836, 59902, 7723, 10},
	{90, 3265734, 90199, 110836, 59902, 7723, 10},
	{87, 21691, 87034, 2756, 19531, 26957, 15}, // Nezekezena
	{103, 20985, 103212, 2059, 59903, 7726, 15}, // Captain Di'ouz
	{102, 16786, 102112, 1128, 7727, 19530, 20}, // Venril Sathir
	{89, 18193, 89000, 360, 7727, 19530, 15}, // Tolapumj
	{103, 21199, 103080, 1037, 7731, 59904, 15}, // Prince Selrach
	{103, 21129, 103055, 1034, 19537, 19538, 20}, // Queen Velazul
	{89, 18439, 89154, 331, 7731, 59904, 20}, // Trakanon
};

template <typename Roll>
inline uint32_t Reward(int era, uint32_t zone, uint32_t instance, int version,
	uint32_t spawn, uint32_t npc, uint32_t table, Roll roll)
{
	if (era < 1 || version || !spawn || (instance && !Trakanon(zone, npc, table))) { return 0; }
	for (const auto &s : Sources) {
		if (s.zone == zone && s.spawn == spawn && s.npc == npc && s.table == table) {
			const int n = roll();
			if (n <= s.chance_each) { return s.first; }
			if (n <= 2 * s.chance_each) { return s.second; }
			break;
		}
	}
	return 0;
}
}
