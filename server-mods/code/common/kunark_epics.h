#pragma once
#include <cstdint>

namespace KunarkEpics {
struct Reward {
	int profession;
	uint32_t original;
	uint32_t ascended;
};

inline constexpr Reward Rewards[] = {
	{1, 10908, 810908}, // jagged blade
	{2, 5532, 805532}, // water sprinkler
	{3, 10099, 810099}, // fiery defender
	{4, 20487, 820487}, // swiftwind
	{4, 20488, 820488}, // earthcaller
	{5, 14383, 814383}, // innoruuks curse
	{6, 20490, 820490}, // nature walkers scimitar
	{7, 10652, 810652}, // celestial fists
	{8, 20542, 820542}, // singing short sword
	{9, 11057, 811057}, // ragebringer
	{10, 10651, 810651}, // spear of fate
	{11, 20544, 820544}, // scythe of the shadowed soul
	{12, 14341, 814341}, // staff of the four
	{13, 28034, 828034}, // orb of mastery
	{14, 10650, 810650}, // staff of the serpent
	{15, 8495, 808495}, // primary claw
	{15, 8496, 808496}, // secondary claw
	{16, 68299, 868299}, // kerasian axe
};

inline constexpr const Reward *Find(uint32_t id)
{
	for (const auto &r : Rewards) {
		if (r.original == id) { return &r; }
	}
	return nullptr;
}

// Only the original and dedicated Ascended versions of the reviewed clicks.
inline constexpr int ClickOwner(uint32_t item_id, int effect)
{
	uint32_t original = 0;
	switch (effect) {
	case 1524: original = 5532; break;
	case 1926: original = 20490; break;
	case 1940: original = 10652; break;
	case 1932: original = 10651; break;
	case 1938: original = 20544; break;
	case 1931: original = 14341; break;
	case 1936: original = 28034; break;
	case 1939: original = 10650; break;
	default: return 0;
	}
	const auto *reward = Find(original);
	return reward && (item_id == original || item_id == reward->ascended) ? reward->profession : 0;
}

inline constexpr int Task(int profession) { return 9850 + profession; }
inline constexpr int Activity(uint32_t id) { return id == 20488 || id == 8496 ? 1 : 0; }

// Public spawns only. No edits to shared loot tables or global expansion access.
// last is inclusive. The classic Reeking Skunk starts spawning at era 3.
struct Trial {
	int last;
	uint32_t zone, spawn, npc, table, item;
	int chance;
};
inline constexpr Trial Trials[] = {
	{2, 32, 6403, 32022, 1114, 4393, 100}, // King Tranix, Copper Medal
	{2, 90, 3265703, 90000, 110836, 9052, 30}, // black reaver, ore
	{2, 102, 16672, 102103, 345, 9053, 100}, // warlord, Gem of the Void
	{2, 102, 16673, 102103, 345, 9053, 100},
	{2, 66, 9910, 66159, 1926, 9054, 100}, // froglok king, padding
	{1, 86, 12887, 86044, 1676, 60207, 25}, // ravishing drolvarg, paw
	{2, 94, 13578, 94012, 103947, 60208, 20}, // raging gorilla, gland
	{2, 94, 13579, 94012, 103947, 60208, 20},
	{2, 94, 13580, 94012, 103947, 60208, 20},
};

template <typename Roll>
inline uint32_t TrialItem(int era, uint32_t zone, uint32_t instance, int version,
	uint32_t spawn, uint32_t npc, uint32_t table, Roll roll)
{
	if (era < 1 || instance || version) { return 0; }
	for (const auto &r : Trials) {
		if (era <= r.last && zone == r.zone && spawn == r.spawn && npc == r.npc && table == r.table) {
			return roll() <= r.chance ? r.item : 0;
		}
	}
	return 0;
}
}
