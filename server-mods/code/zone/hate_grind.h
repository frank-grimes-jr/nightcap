#pragma once
#include "common/dungeon_policy.h"

namespace NightcapDungeon::HateGrind {
// Dedicated private identity. Public spawn 58862 is occupied by drake 1846
// in the private layout. Never share its overrides, checkpoint or timer.
inline constexpr uint32_t Spawn = 9458862;
inline constexpr uint32_t Group = 48315;
inline constexpr uint32_t NPCType = 186150;

inline bool Enabled(uint32_t zone_id, Mode mode)
{
	return zone_id == 186 && mode == Mode::Grind;
}

inline bool Matches(uint32_t spawn, uint32_t npc)
{
	return spawn == Spawn && npc == NPCType;
}
}
