#include "common/kunark_single_roll.h"
#include <cassert>
#include <set>

int main()
{
	using namespace NightcapKunark;
	std::set<uint32_t> pools;
	for (const auto &s : SinglePools) {
		assert(pools.insert(s.pool).second);
		assert(SingleRoll(1, s.zone, 0, 0, false, s.npc, s.table, s.pool));
		assert(!SingleRoll(0, s.zone, 0, 0, false, s.npc, s.table, s.pool));
		assert(SingleRoll(1, s.zone, 1, 0, false, s.npc, s.table, s.pool) ==
			(s.npc == 89154 && (s.pool == 766 || s.pool == 990101)));
		assert(!SingleRoll(1, s.zone, 0, 1, false, s.npc, s.table, s.pool));
		assert(!SingleRoll(1, s.zone, 0, 0, true, s.npc, s.table, s.pool));
		assert(!SingleRoll(1, 0, 0, 0, false, s.npc, s.table, s.pool));
		assert(!SingleRoll(1, s.zone, 0, 0, false, 0, s.table, s.pool));
		assert(!SingleRoll(1, s.zone, 0, 0, false, s.npc, 0, s.pool));
	}
	assert(pools.size() == 25);
	assert(!SingleRoll(1, 89, 0, 0, false, 89154, 331, 764));
	assert(!SingleRoll(1, 104, 0, 0, false, 104014, 337, 963229));
}
