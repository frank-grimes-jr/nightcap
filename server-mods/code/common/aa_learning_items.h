#pragma once
#include <cstdint>

namespace NightcapAALearning {
constexpr int LearnAbilitySpell = 11370;

struct Tome {
	uint32_t item;
	uint32_t script;
	int family;
	int ordinal;
	bool Expendable() const { return family != 575; }
};

inline const Tome *Find(uint32_t item_id)
{
	static constexpr Tome tomes[] = {
		{37589, 3484, 3208, 1}, {37598, 3485, 3203, 1}, {37373, 3485, 3203, 1},
		{37590, 3486, 3204, 1}, {37596, 3487, 3205, 1},
		{39749, 9846, 3209, 1}, {39750, 9847, 3210, 1},
		{45974, 13381, 3218, 1}, {45975, 13382, 3219, 1},
		{98471, 3751, 575, 1}, {98472, 3751, 575, 2}, {98473, 3751, 575, 3}
	};
	for (const auto &tome : tomes) {
		if (tome.item == item_id) { return &tome; }
	}
	return nullptr;
}
}
