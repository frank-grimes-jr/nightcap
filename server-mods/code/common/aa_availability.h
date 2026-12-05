#pragma once

#include <cstdint>

namespace NightcapAAAvailability {

// Family 150 combines the native Mastery of the Past class lines. The six
// classes from disabled family 251 never had Spell Casting Expertise access.
// Class masks here use the in-memory/client convention: bit N is class N.
inline bool WaivesPrerequisite(int ability_id, int prerequisite_id, uint32_t held_classes)
{
	constexpr uint32_t independent_classes = (1u << 2) | (1u << 3) | (1u << 4) |
		(1u << 6) | (1u << 10) | (1u << 15);
	return ability_id == 150 && prerequisite_id == 26 && (held_classes & independent_classes);
}

struct CombatFuryVariant { int family; uint32_t database_mask; };
inline constexpr CombatFuryVariant CombatFuryVariants[] = {
	{30, 49365}, // Warrior, Paladin, Shadow Knight, Monk, Bard, Beastlord, Berserker
	{310, 256},  // Rogue
	{311, 8}     // Ranger
};

inline bool IsCombatFury(int ability_id)
{
	return ability_id == 30 || ability_id == 310 || ability_id == 311;
}

// The three class-specific PEQ chains represent the same THJ ability. Select
// the highest usable rank. A fixed tie order keeps packet and purchase paths
// in agreement even when the underlying ownership map is unordered.
template<class UsableRanks>
int CombatFuryFamily(uint32_t held_classes, const UsableRanks &usable)
{
	int selected = 30;
	int highest = -1;
	for (const auto &variant : CombatFuryVariants) {
		if (!(held_classes & (variant.database_mask << 1))) {
			continue;
		}
		const auto it = usable.find(variant.family);
		const int ordinal = it == usable.end() ? 0 : static_cast<int>(it->second.first);
		if (ordinal > highest) {
			highest = ordinal;
			selected = variant.family;
		}
	}
	return selected;
}

} // namespace NightcapAAAvailability
