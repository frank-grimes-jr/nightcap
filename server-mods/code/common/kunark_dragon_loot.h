#pragma once
#include <cstdint>

namespace NightcapKunark {
inline constexpr bool Trakanon(uint32_t zone, uint32_t npc, uint32_t table)
{
	return zone == 89 && npc == 89154 && table == 331;
}

// Dedicated guaranteed pools. Applies equally to the corresponding quest
// encounter inside a version-zero instance. Never collapse the gear pools.
inline constexpr bool DragonQuestPool(uint32_t zone, uint32_t npc, uint32_t table, uint32_t pool)
{
	switch (npc) {
		case 83249:  return zone == 83 && table == 110009 && pool == 175024; // Swamp Dragon Crystal
		case 89181:  return zone == 89 && table == 13355 && pool == 22076;   // Bard's Trakanon
		case 91090:  return zone == 91 && table == 1068 && pool == 22277;    // Impure Heart
		case 91097:  return zone == 91 && table == 14444 && pool == 23064;   // Worn and Ancient Book
		case 91193:  return zone == 91 && table == 110059 && pool == 175187; // Rithnok's Soulstone
		case 96073:  return zone == 96 && table == 110127 && pool == 176170; // Triggered Pod
		case 96089:  return zone == 96 && table == 14255 && pool == 22643;   // Public Pod
		case 108517: return zone == 108 && table == 87657 && pool == 4877;   // Green scales
		default:     return false;
	}
}

// Mixed pools can select a material on more than one attempt or from
// different optional pools. Only suppress repeats of the same material.
inline constexpr bool DragonMaterial(uint32_t zone, uint32_t npc, uint32_t table, uint32_t pool, uint32_t item)
{
	switch (npc) {
		case 86014:
			return zone == 86 && table == 3138 && (pool == 5985 || (pool >= 175046 && pool <= 175048)) &&
				(item == 11602 || item == 19070 || item == 9240);
		case 91090:
			return zone == 91 && table == 1068 && pool == 2172 && item == 11622;
		case 91093:
			return zone == 91 && table == 4475 && (pool == 8554 || (pool >= 175049 && pool <= 175051) ||
				pool == 175133) && (item == 11622 || item == 19071);
		case 94009:
			return zone == 94 && table == 4535 && (pool == 8662 || (pool >= 175129 && pool <= 175132)) &&
				(item == 11582 || item == 19071);
		case 96089:
			return zone == 96 && table == 14255 && ((pool == 8665 && item == 19070) ||
				(pool == 8668 && item == 11583));
		default:
			return false;
	}
}
}
