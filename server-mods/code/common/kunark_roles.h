#pragma once

#include "kunark_sustain.h"

// Additional bonuses for the same earned equipment and stock raid scope.
// Keep held Monk builds on the existing curve, including their pets.
namespace KunarkRoles {
inline int Points(int equipped, bool monk)
{
	return monk ? 0 : KunarkSustain::Points(equipped);
}

inline bool Pet(uint32_t spell)
{
	return KunarkSustain::Elemental(spell) || spell == 1574 || spell == 1622 || spell == 2631;
}

inline int64_t PetIncoming(int64_t damage, int points)
{
	return damage > 0 ? damage - damage * (8 * points) / 100 : damage;
}

inline int64_t Strike(int64_t damage, int points, int per_piece)
{
	// After crit and heroic scaling. Limit the addition on very weak hits.
	return damage > 0 ? damage + std::min<int64_t>(damage * 2, points * per_piece) : damage;
}

inline bool Direct(uint16_t id)
{
	// Also cover Discordant Mind, Reckoning and Frost in the legal rotations.
	return id == 673 || id == 1543 || id == 1605 ||
		(KunarkSustain::Direct(id) && id != 1613 && id != 1618);
}

inline int64_t Spell(int64_t value, int points, bool periodic)
{
	if (value >= 0 || !points) { return value; }
	const int rate = periodic ? 10 : 15;
	const int cap = periodic ? 60 : 300;
	return value + std::max<int64_t>(value * (rate * points) / 100, -cap * points);
}

inline int Cost(uint16_t spell, int cost, int points, bool self, bool pressure)
{
	if (cost <= 0 || !points) { return cost; }
	int rate = 0;
	if (self) {
		if (pressure && (spell == 9 || spell == 15 || spell == 1518 || spell == 1519)) {
			rate = spell == 1519 ? 6 : 4;
		}
	} else if (Direct(spell) || KunarkSustain::Periodic(spell)) {
		rate = 3;
	}
	return cost - cost * (points * rate) / 100;
}
}
