#include <array>
#include <cassert>
#include <cstdint>
#include <string>
using uint8 = uint8_t;
constexpr int INVALID_INDEX = -1;
constexpr int invWhereWorn = 1, invWherePersonal = 2, invWhereBank = 4, invWhereCursor = 8;
namespace Class { constexpr int Magician = 13; }
namespace Chat { constexpr int Yellow = 1, Red = 2; }
namespace NightcapPetArmor {
constexpr int DimensionalArmoryRank = 16001, DimensionalRingID = 990055;
constexpr std::array<int, 22> Slots{};
}
namespace Strings {
unsigned ToUnsignedInt(const std::string &text) { return std::stoul(text); }
}
struct Seperator { std::array<const char *, 4> arg; };
struct Trade { bool With() { return true; } };
struct Inventory {
	bool owned = false, carried = false, empty = true;
	bool CursorEmpty() { return empty; }
	int HasItem(int id, int, int places = 255) {
		assert(id == 990055);
		return (places & invWhereBank ? owned : carried) ? 23 : INVALID_INDEX;
	}
};
struct Client {
	Inventory m_inv;
	Trade *trade = nullptr;
	bool client_data_loaded = true, m_multiclass_state_valid = true, m_pet_armor_transfer_valid = true;
	bool m_pet_state_valid = true, auto_attack = false, owned_aa = true, safe = true;
	bool storage = true, summon_result = true, called = false;
	int level = 50;
	std::array<int,3> classes{1,13,11};
	bool Connected() { return true; }
	bool HasValidEarnedAAState() { return true; }
	bool IsZoning() { return false; }
	int GetLevel() { return level; }
	int GetAA(int id) { assert(id == 16001); return owned_aa; }
	unsigned GetAAClassMask() {
		unsigned mask = 0;
		for (int id : classes) { if (id) mask |= 1u << id; }
		return mask;
	}
	int GetClass() { return classes[0]; }
	int GetClass2() { return classes[1]; }
	int GetClass3() { return classes[2]; }
	bool IsDead() { return false; }
	bool IsEngaged() { return !safe; }
	int GetAggroCount() { return 0; }
	bool IsCasting() { return false; }
	bool IsStunned() { return false; }
	bool IsMezzed() { return false; }
	bool IsFeared() { return false; }
	bool IsAIControlled() { return false; }
	bool GetTradeskillObject() { return false; }
	bool IsLooting() { return false; }
	int GetMerchantSessionEntityID() { return 0; }
	bool IsTrader() { return false; }
	bool IsBuyer() { return false; }
	bool LoadPetArmor() { return storage; }
	void Message(int, const char *) {}
	bool SummonItem(int id) { assert(id == 990055); called = true; return summon_result; }
	void ManagePetArmorSlot(const std::string &verb, uint8 pet, uint8 slot, bool armory) {
		assert(pet == 13 && slot == 21 && armory && (verb == "equip" || verb == "remove"));
		called = true;
	}
	bool CanAccessDimensionalArmory();
	bool SummonDimensionalArmoryRing();
	void UseDimensionalArmorySlot(const Seperator *);
};

int main()
{
	for (auto order : {std::array<int,3>{13,1,17}, {17,13,1}, {1,17,13}}) {
		Client c;
		c.classes = order;
		assert(c.SummonDimensionalArmoryRing() && c.called);
	}
	Client c;
	c.classes = {1, 11, 17};
	assert(!c.SummonDimensionalArmoryRing() && !c.called);
	c.classes[2] = 13;
	c.level = 49;
	assert(!c.SummonDimensionalArmoryRing() && !c.called);
	c.level = 50;
	c.owned_aa = false;
	assert(!c.SummonDimensionalArmoryRing() && !c.called);
	c.owned_aa = true;
	c.m_inv.owned = true;
	assert(!c.SummonDimensionalArmoryRing() && !c.called);
	c.m_inv.owned = false;
	c.m_inv.empty = false;
	assert(!c.SummonDimensionalArmoryRing() && !c.called);
	c.m_inv.empty = true;
	c.summon_result = false;
	assert(!c.SummonDimensionalArmoryRing() && c.called);

	Seperator request{{"#nightcappet","armory","equip","21"}};
	c.called = false;
	c.m_inv.owned = true;
	c.UseDimensionalArmorySlot(&request); // banked ring
	assert(!c.called);
	c.m_inv.carried = true;
	for (const char *index : {"22", "-1", "0a", "4294967296", ""}) {
		request.arg[3] = index;
		c.UseDimensionalArmorySlot(&request);
		assert(!c.called);
	}
	request.arg[3] = "21";
	request.arg[2] = "replace";
	c.UseDimensionalArmorySlot(&request);
	assert(!c.called);
	request.arg[2] = "remove";
	c.safe = false;
	c.UseDimensionalArmorySlot(&request);
	assert(!c.called);
	c.safe = true;
	c.storage = false;
	c.UseDimensionalArmorySlot(&request);
	assert(!c.called);
	c.storage = true;
	c.classes = {1,2,3};
	c.UseDimensionalArmorySlot(&request); // previous chat link after class release
	assert(!c.called);
	c.classes[1] = 13;
	for (const char *action : {"remove", "equip"}) {
		request.arg[2] = action;
		c.UseDimensionalArmorySlot(&request);
		assert(c.called);
		c.called = false;
	}
}
