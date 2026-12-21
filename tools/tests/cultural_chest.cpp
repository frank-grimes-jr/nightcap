// C++17, compiled against the shipping Refresh body by test_cultural_access.py.
#include "zone/raid_augment.h"
#include "zone/cultural_sets.h"
#include "common/tradeskill_policy.h"
#include <cassert>
#include <iostream>
#include <vector>

namespace EQ {
namespace invslot { constexpr int slotChest = 17; }
namespace invaug { constexpr int SOCKET_COUNT = 6; }
}

struct Item {
	unsigned id = 0, Slots = 131072, Deity = 0;
	int AugSlotType[6] = {7, 21, 22}, AugSlotVisible[6] = {1, 1, 1};
	int Mana = 1;
	const Item *aug[6] = {};
	bool IsClassCommon() const { return true; }
	unsigned GetID() const { return id; }
	unsigned GetItemRequiredLevel(bool) const { return 45; }
	const Item *GetItem() const { return this; }
	const Item *GetAugment(int i) const { return aug[i]; }
	unsigned GetAugmentItemID(int i) const { return aug[i] ? aug[i]->id : 0; }
};

class Client {
public:
	Item chest;
	NightcapRaidAug::State raid_augment;
	int level = 60;
	bool allowed = true, worn = true;
	unsigned mask = 256;
	const Client& GetInv() const { return *this; }
	unsigned GetDeityBit() const { return mask; }
	int GetLevel() const { return level; }
	bool CanEquipItem(const Item *) const { return allowed; }
	const Item *GetItem(int slot) const { return worn && slot == 17 ? &chest : nullptr; }
};

#include "refresh.inc"

struct Stats { int AC = 0, HP = 0, Mana = 0, ATK = 0; };

int main() {
	Client c;
	auto &slot = c.chest;
	Item gem{186443, 923268}, reward{963223};
	auto check = [&](int count, int era = 1) {
		NightcapRaidAug::Refresh(c);
		Stats inc;
		auto actual = CulturalArmor::Peak(c, inc, NightcapRaidAug::Original(c.raid_augment.item), [&] { return era; });
		bool robe = slot.id == 624282 || slot.id == 624294 || slot.id == 624306;
		assert(int(actual) == count && inc.AC == 2*count && inc.HP == (robe ? 125 : 25)*count);
		assert(inc.Mana == (robe ? 130 : slot.Mana ? 20 : 0)*count && inc.ATK == (slot.Mana ? 0 : 4*count));
	};
	int count = 0;
	for (int host = 0; host < 41; ++host) {
		assert(std::cin >> slot.id >> slot.Deity >> slot.Mana);
		c.mask = slot.Deity;
		slot.aug[0] = &gem;
		slot.aug[2] = nullptr;
		assert(!NightcapRaidAug::CanInsert(slot, 1, false) && NightcapRaidAug::CanInsert(slot, 2, false));
		check(0);
		slot.aug[2] = &reward;
		assert(!NightcapRaidAug::CanInsert(slot, 2, false) && NightcapRaidAug::CanInsert(slot, 2, true));
		for (unsigned base = 963223; base <= 963228; ++base) {
			for (unsigned quality = 0; quality < 4; ++quality) {
				reward.id = base + 32*quality;
				for (unsigned profile = 186443; profile <= 186444; ++profile) {
					for (unsigned g = 0; g < 4; ++g) {
						gem.id = profile + 200000*g;
						check(1);
						assert(c.raid_augment.item == reward.id && c.raid_augment.socket == 2);
						++count;
					}
				}
			}
		}
		check(0, 0);
		if (slot.Deity) { c.mask = 0; check(0); c.mask = slot.Deity; }
		slot.AugSlotVisible[0] = 0; check(0); slot.AugSlotVisible[0] = 1;
		gem.Slots = 1048576; check(0); gem.Slots = 923268;
		c.level = 59; check(0); c.level = 60;
		c.allowed = false; check(0); c.allowed = true;
		c.worn = false; check(0); c.worn = true;
		slot.aug[0] = nullptr; check(0); slot.aug[0] = &gem;
		reward.id = 963222; check(0); reward.id = 963223;
		gem.id = 186435; check(0); gem.id = 186443;
		slot.AugSlotType[2] = 0; check(0); slot.AugSlotType[2] = 22;
		slot.aug[2] = nullptr; check(0);
	}
	assert(count == 41*6*4*2*4);
	slot.id = 623411; slot.Deity = c.mask = 256; slot.aug[2] = &reward; check(0);
	slot.id = 623887; check(1); c.mask = 64; check(0);
	std::cout << count << " native chest, gem and trophy combinations passed\n";
	using namespace NightcapTradeskill;
	for (unsigned recipe = 0; recipe < 14; ++recipe) {
		std::vector<Ingredient> needs;
		std::vector<Stack> stacks;
		std::vector<Use> uses;
		for (uint16_t i = 0; i < 5; ++i) {
			unsigned item;
			assert(std::cin >> item);
			needs.push_back({item, 1});
			stacks.push_back({i, item, 1});
		}
		assert(Plan(stacks, needs, uses) && Exact(stacks, uses));
		stacks[1].quantity = 2;
		assert(Plan(stacks, needs, uses) && !Exact(stacks, uses) && uses[1].quantity == 1);
		for (auto &stack : stacks) {
			if (stack.item_id == 22519) { stack.item_id = 22564; }
		}
		assert(!Plan(stacks, needs, uses) && !Plan(stacks, needs, uses, false));
	}
	std::cout << "14 material plans passed exact, surplus and wrong ingredient controls\n";
}
