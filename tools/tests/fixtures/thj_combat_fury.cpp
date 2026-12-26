#include "common/aa_availability.h"
#include <algorithm>
#include <cassert>
#include <cstring>
#include <map>
#include <utility>
#include <vector>

using namespace NightcapAAAvailability;
struct Ability {};
struct Rank { std::vector<int> effects; };
struct StatBonuses { int critical_chance; };
struct Zone {
	Ability ability;
	std::map<std::pair<int,int>, Rank> ranks;
	auto GetAlternateAdvancementAbilityAndRank(int family, int ordinal) {
		return std::make_pair(&ability, &ranks.at({family, ordinal}));
	}
} game_zone;
Zone *zone = &game_zone;
struct Mob {
	unsigned held = 0;
	std::map<unsigned, std::pair<unsigned,unsigned>> aa_ranks;
	bool IsClient() const { return true; }
	Mob *CastToClient() { return this; }
	unsigned GetAAClassMask() const { return held; }
	void ApplyAABonuses(const Rank &r, StatBonuses *result) { result->critical_chance += r.effects.at(0); }
	void CalcAABonuses(StatBonuses *);
};

int main() {
	const int value[] = {0,15,40,75,146,172,198};
	for (const auto variant : CombatFuryVariants) {
		for (int n=1; n<=6; ++n) {
			zone->ranks[{variant.family,n}].effects = {value[n]};
		}
	}
	zone->ranks[{999,1}].effects = {7};
	// All possible rank combinations on a Warrior/Rogue/Ranger, including
	// duplicate equal tiers, and an unrelated contribution that must persist.
	for (int shared=0; shared<=6; ++shared) {
		for (int rogue=0; rogue<=6; ++rogue) {
			for (int ranger=0; ranger<=6; ++ranger) {
				Mob actor; actor.held = (1u<<1)|(1u<<9)|(1u<<4);
				if (shared) { actor.aa_ranks[30] = {shared,0}; }
				if (rogue) { actor.aa_ranks[310] = {rogue,0}; }
				if (ranger) { actor.aa_ranks[311] = {ranger,0}; }
				actor.aa_ranks[999] = {1,0};
				StatBonuses bonuses{};
				actor.CalcAABonuses(&bonuses);
				assert(bonuses.critical_chance == 7 + value[std::max({shared, rogue, ranger})]);
			}
		}
	}
}
