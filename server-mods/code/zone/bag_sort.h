#pragma once

#include "common/item_data.h"
#include <algorithm>
#include <array>
#include <cstdint>
#include <string>
#include <string_view>
#include <tuple>
#include <vector>

namespace NightcapBagSort {
enum class Category { Gems, Armor, Weapons, Jewelry, Food, Drink, Spells, Augments, Supplies, Materials, Other, Empty };

inline bool OrdinaryBag(uint8_t type)
{
	using namespace EQ::item;
	return type <= BagTypeLargeChest && type != BagTypeQuiver;
}

inline std::string Fold(std::string name)
{
	for (auto &c : name) {
		if (c >= 'A' && c <= 'Z') { c += 'a' - 'A'; }
	}
	return name;
}

inline Category Classify(const EQ::ItemData &item, const std::string &name)
{
	using namespace EQ::item;
	// Classic PEQ also uses Misc for loose stones. Match the final word so a
	// Star Ruby sorts with a Ruby, while a Ruby Pendant remains equipment.
	if (!item.Slots && (item.ItemType == ItemTypeJewelry || item.ItemType == ItemTypeMisc || item.ItemType == ItemTypeCombinable)) {
		static const char *const stones[] = {"agate", "alexandrite", "amber", "amethyst", "aquamarine", "beryl",
			"bloodstone", "carnelian", "cat's eye agate", "diamond", "emerald", "garnet", "gem", "gemstone",
			"heliotrope", "jacinth", "jade", "jasper", "lapis lazuli", "malachite", "moonstone", "onyx",
			"opal", "pearl", "peridot", "quartz", "ruby", "sapphire", "sardonyx", "spinel", "topaz", "turquoise"};
		for (const std::string_view stone : stones) {
			if (name.size() >= stone.size()) {
				const auto start = name.size() - stone.size();
				if ((start == 0 || name[start - 1] == ' ') && name.compare(start, stone.size(), stone) == 0) { return Category::Gems; }
			}
		}
	}
	switch (item.ItemType) {
	case ItemTypeArmor: case ItemTypeShield: return Category::Armor;
	case ItemType1HSlash: case ItemType2HSlash: case ItemType1HPiercing: case ItemType2HPiercing:
	case ItemType1HBlunt: case ItemType2HBlunt: case ItemTypeBow: case ItemTypeMartial:
	case ItemTypeLargeThrowing: case ItemTypeSmallThrowing: case ItemTypeArrow: return Category::Weapons;
	case ItemTypeJewelry: case ItemTypeCharm: return Category::Jewelry;
	case ItemTypeFood: return Category::Food;
	case ItemTypeDrink: case ItemTypeAlcohol: return Category::Drink;
	case ItemTypeScroll: case ItemTypeSpell: case ItemTypeBook: return Category::Spells;
	case ItemTypeAugmentation: return Category::Augments;
	case ItemTypeBandage: case ItemTypePotion: case ItemTypePoison: case ItemTypeFishingBait: return Category::Supplies;
	default: return item.Tradeskills ? Category::Materials : Category::Other;
	}
}

struct Slot {
	int16_t id;
	uint8_t capacity;
	uint8_t size;
	Category group;
	std::string name;
	uint32_t item_id;
};

// Returns a source index for each destination, including empty slots.
inline std::vector<size_t> Plan(const std::vector<Slot> &slots)
{
	std::vector<size_t> remaining;
	std::array<int, 256> spare{};
	for (size_t i = 0; i < slots.size(); ++i) {
		remaining.push_back(i);
		// For each size, count capable slots minus objects that require them.
		for (int size = 1; size <= slots[i].capacity; ++size) { ++spare[size]; }
		for (int size = 1; size <= slots[i].size; ++size) { --spare[size]; }
	}
	std::stable_sort(remaining.begin(), remaining.end(), [&](auto a, auto b) {
		const auto &x = slots[a], &y = slots[b];
		return std::tie(x.group, x.name, x.item_id) < std::tie(y.group, y.name, y.item_id);
	});
	std::vector<size_t> plan;
	for (const auto &slot : slots) {
		int minimum = 0;
		for (int size = 1; size <= slot.capacity; ++size) {
			if (spare[size] == 0) { minimum = size; }
		}
		const auto next = std::find_if(remaining.begin(), remaining.end(), [&](auto i) {
			return minimum <= slots[i].size && slots[i].size <= slot.capacity;
		});
		if (next == remaining.end()) { return {}; }
		for (int size = slots[*next].size + 1; size <= slot.capacity; ++size) { --spare[size]; }
		plan.push_back(*next);
		remaining.erase(next);
	}
	return plan;
}
}
