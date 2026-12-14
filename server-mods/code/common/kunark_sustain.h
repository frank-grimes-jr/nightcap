#pragma once

#include <algorithm>
#include <cstdint>
#include <iterator>

class Client;
class Mob;
namespace KunarkSustain {
// Keep aligned with the reviewed item families in docs/qa/kunark/combat.csv.
inline constexpr uint32_t Families[] = {
	1606, 1624, 1626, 1627, 1628, 4132, 4133, 4138, 4515, 4516,
	4517, 4518, 4519, 4520, 4521, 4522, 4523, 4524, 4525, 4526,
	4527, 4528, 4529, 4530, 4531, 4532, 4533, 4534, 4535, 4536,
	4537, 4538, 4539, 4540, 4541, 4542, 4543, 4544, 4545, 4546,
	4547, 4548, 4549, 4550, 4551, 4552, 4553, 4554, 4555, 4556,
	4557, 4558, 4559, 4560, 4561, 4562, 4563, 4564, 4565, 4566,
	4567, 4568, 4569, 4570, 4571, 4572, 4573, 4574, 4575, 4576,
	4577, 4582, 5460, 5461, 5462, 5463, 5464, 5465, 5466, 5624,
	5636, 5638, 5708, 5840, 5841, 6478, 6606, 6674, 6675, 6676,
	6677, 6678, 6679, 7276, 9206, 10383, 10821, 10845, 10851, 10912,
	10913, 11584, 11585, 11586, 11587, 11588, 11668, 14709, 24616, 24617,
	24629, 24648, 55494, 55495, 55496, 55497, 55498, 55499, 55500, 62233,
	62238, 62241,
};

inline bool EligibleItem(uint32_t id)
{
	return id >= 200000 && id < 800000 &&
		std::binary_search(std::begin(Families), std::end(Families), id % 200000);
}

inline bool Raid(uint32_t zone_id, uint32_t npc)
{
	if (zone_id != npc / 1000) { return false; }
	switch (npc) {
	case 86014: case 89154: case 91093: case 94009: case 96089:
	case 102112: case 103055: case 103056: case 103080: case 105153:
	case 108509: case 108510: case 108511: case 108512: case 108513: case 108517:
		return true;
	default:
		return false;
	}
}

inline int Points(int pieces) { return std::clamp(pieces, 0, 5); }
inline int Mana(int pieces) { return 5 * Points(pieces); }
inline float Channel(float chance, int pieces)
{
	// Never erase better AA or focus results. Movement still applies afterwards.
	return std::max(chance, std::min(95.0f, chance + 2.0f * Points(pieces)));
}

inline int Recast(uint32_t spell, int existing, int pieces)
{
	return spell == 4499 || spell == 4503 ? std::max(existing, 10 * Points(pieces)) : existing;
}

// General and frontal stun saves roll independently. Cap the probability
// of either succeeding, without increasing a weaker second save.
inline void LimitStun(int &frontal, int &general)
{
	frontal = std::min(frontal, 85);
	const int first = std::max(0, frontal);
	general = std::min(general, (85 - first) * 100 / (100 - first));
}

inline int RemedyCost(int mana, float hp)
{
	return hp < 35 && mana > 0 ? mana - mana / 5 : mana;
}

inline int EvasiveAccuracy(int accuracy)
{
	return accuracy > 0 ? static_cast<int>(static_cast<int64_t>(accuracy) * 122 / 100) : accuracy;
}

inline constexpr int DefensiveOffset = 30;
bool Encounter(Client *c, Mob *opponent);
int Equipped(Client *c, Mob *opponent = nullptr);

// Stock spells reviewed for the single-target Kunark rotations.
inline bool Direct(uint16_t id)
{
	return id == 71 || id == 510 || id == 671 || id == 1586 || id == 1607 ||
		id == 1613 || id == 1618 || id == 1637 || id == 1640 || id == 1658 ||
		id == 1661 || id == 1663 || id == 1698 || id == 1769 || id == 1638;
}
inline bool Periodic(uint16_t id)
{
	return id == 259 || id == 436 || id == 1508 || id == 1590 || id == 1601 ||
		id == 1615 || id == 1620;
}
inline bool Support(uint16_t id)
{
	return id == 9 || id == 15 || id == 17 || id == 95 || id == 96 || id == 1518 || id == 1519;
}
inline int Preserve(int cost, int pieces, bool support)
{
	return cost > 0 ? cost - cost * Points(pieces) * (support ? 3 : 5) / 100 : cost;
}
inline int64_t SpellDamage(int64_t value, int pieces)
{
	return value < 0 ? value + value * Points(pieces) * 4 / 100 : value;
}
inline int Melee(int pieces) { return Points(pieces) * 2; }
inline bool Elemental(uint16_t id) { return id >= 1671 && id <= 1678; }
}
