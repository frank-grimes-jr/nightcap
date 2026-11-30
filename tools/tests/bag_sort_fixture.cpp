#include "zone/bag_sort.h"
#include "zone/bag_sort_storage.h"
#include <cassert>
#include <iostream>
#include <numeric>
#include <random>

using namespace NightcapBagSort;

int main(int argc, char **argv)
{
	if (argc == 2 && std::string(argv[1]) == "--sql") {
		const std::vector<Move> moves = {{251,252,8,111,12}, {252,253,8,222,1}, {253,251,9,333,32767}};
		const auto updates = BuildUpdates(7, moves);
		std::cout << updates.stage << "\n" << updates.place << "\n" << Transaction(7, moves) << "\n";
		return 0;
	}
	using namespace EQ::item;
	assert(OrdinaryBag(BagTypeBackPack) && OrdinaryBag(BagTypeLargeChest));
	assert(!OrdinaryBag(BagTypeQuiver) && !OrdinaryBag(BagTypeBandolier) && !OrdinaryBag(BagTypeSewingKit));
	EQ::ItemData item{};
	item.ItemType = ItemTypeMisc;
	assert(Classify(item, Fold("Black Sapphire")) == Category::Gems);
	assert(Classify(item, "diamond dust") == Category::Other);
	item.ItemType = ItemTypeJewelry;
	item.Slots = 4;
	assert(Classify(item, "diamond") == Category::Jewelry);
	item.ItemType = ItemTypeArmor;
	assert(Classify(item, "ruby breastplate") == Category::Armor);
	item.ItemType = ItemTypeFood;
	assert(Classify(item, "bread") == Category::Food);
	item.ItemType = ItemTypeDrink;
	assert(Classify(item, "water") == Category::Drink);
	std::mt19937 rng(420);
	for (int test = 0; test < 500; ++test) {
		std::vector<Slot> slots;
		for (int i = 0, n = 1 + rng() % 7; i < n; ++i) {
			const auto capacity = uint8_t(rng() % 5);
			const auto group = rng() % 4 == 0 ? Category::Empty : Category(rng() % 4);
			const auto size = uint8_t(group == Category::Empty ? 0 : rng() % (capacity + 1));
			slots.push_back({int16_t(251+i), capacity, size, group, group == Category::Empty ? "" : std::to_string(rng()%3),
				group == Category::Empty ? 0u : 1u});
		}
		const auto plan = Plan(slots);
		assert(plan.size() == slots.size());
		std::vector<size_t> candidate(slots.size());
		std::iota(candidate.begin(), candidate.end(), 0);
		std::vector<Slot> sorted;
		for (size_t i = 0; i < slots.size(); ++i) {
			assert(plan[i] < slots.size() && std::count(plan.begin(), plan.end(), plan[i]) == 1);
			assert(slots[plan[i]].size <= slots[i].capacity);
			auto placed = slots[plan[i]];
			placed.capacity = slots[i].capacity;
			sorted.push_back(placed);
		}
		assert(Plan(sorted) == candidate);
		// Independently enumerate every legal layout and check lexicographic minimality.
		do {
			bool fits = true;
			for (size_t i = 0; i < slots.size(); ++i) { fits &= slots[candidate[i]].size <= slots[i].capacity; }
			if (!fits) { continue; }
			for (size_t i = 0; i < slots.size(); ++i) {
				const auto &a = slots[plan[i]], &b = slots[candidate[i]];
				const auto x = std::tie(a.group,a.name,a.item_id,plan[i]);
				const auto y = std::tie(b.group,b.name,b.item_id,candidate[i]);
				assert(x <= y);
				if (x != y) { break; }
			}
		} while (std::next_permutation(candidate.begin(),candidate.end()));
	}
	std::cout << "500 bag layouts passed permutation, fit, repeat-sort and exhaustive order checks.\n";
}
