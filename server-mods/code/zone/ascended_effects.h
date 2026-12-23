#pragma once
#include "../common/ascended_abilities.h"
#include "nightcap_fixed_aa_duration.h"

namespace Ascended {
// Only an equipped item that passed SpellFinished may deliver this one self effect.
// Each engine boundary takes its token before hooks can run nested spells.
struct Delivery {
	inline static thread_local uint32_t pending = 0;
	static bool Take(uint32_t spell)
	{
		const bool allowed = pending && pending == spell;
		pending = 0;
		return allowed;
	}
	template<class Fn> static bool Send(uint32_t spell, Fn apply)
	{
		struct Restore { uint32_t saved; ~Restore() { pending = saved; } } restore{pending};
		pending = spell;
		return apply();
	}
};

// State lives on the normal saved buff. Refuse expired rows even between process frames.
template<class Owner> int LiveSlot(Owner *owner, Effect spell)
{
	for (int i = 0; i < owner->GetMaxTotalSlots(); ++i) {
		auto& buff = owner->GetBuffs()[i];
		if (buff.spellid == spell && buff.caston_z > 0 &&
			NightcapFixedAA::Remaining(buff, NightcapFixedAA::Now(), false) > 0) {
			return i;
		}
	}
	return -1;
}
}
