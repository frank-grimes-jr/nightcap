#pragma once

#include <algorithm>
#include <cstdint>

namespace NightcapAAExecute {

// Classic solo tuning. Stronger purchased ranks increase both ceilings.
// Only the player AA contribution passes through this function.
template<class MobType>
int64_t Damage(MobType *attacker, MobType *target, int64_t damage)
{
	if (!attacker || !attacker->IsClient() || damage <= 0) {
		return damage;
	}
	if (!target || !target->IsNPC() || target->IsOfClientBot() || target->IsRaidTarget() ||
		target->IsRareSpawn() || target->GetOwnerID() || target->CastToNPC()->GetSwarmInfo() ||
		target->GetLevel() > attacker->GetLevel() || target->GetMaxHP() <= 0) {
		return 0;
	}
	const int64_t level = attacker->GetLevel();
	const int64_t percent = std::min<int64_t>(15, 2 + damage / 10000);
	const int64_t hp = target->GetMaxHP();
	const int64_t hp_limit = hp / 100 * percent + hp % 100 * percent / 100;
	const int64_t level_limit = level * level * percent / 100;
	return std::min(damage, std::max<int64_t>(1, std::min(hp_limit, level_limit)));
}

} // namespace NightcapAAExecute
