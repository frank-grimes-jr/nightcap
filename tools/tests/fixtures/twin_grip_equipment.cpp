#include <cassert>
#include <map>
namespace Chat { enum { Yellow, White }; }
namespace Deity { int GetBitmask(int value) { return value; } }
namespace EQ {
namespace invslot { constexpr int slotPrimary=13, slotSecondary=14, GENERAL_BEGIN=23, slotCursor=33; }
namespace invbag { constexpr int CURSOR_BAG_BEGIN=331, CURSOR_BAG_END=340; }
struct ItemData {
	bool two = true;
	int Size = 3, Deity = 1;
	bool IsType2HWeapon() const { return two; }
};
struct ItemInstance {
	ItemData data;
	bool common = true, weapon = true, primary = true;
	int required = 50;
	const ItemData *GetItem() const { return &data; }
	bool IsClassCommon() const { return common; }
	bool IsWeapon() const { return weapon; }
	bool IsEquipable(int slot) const { return primary && slot == 13; }
	bool IsSlotAllowed(int slot) const { return IsEquipable(slot); }
	int GetItemRequiredLevel(bool augments) const { assert(augments); return required; }
};
}
struct Inventory {
	std::map<int, EQ::ItemInstance*> slots;
	EQ::ItemInstance *GetItem(int slot) { return slots[slot]; }
	int queued = 0;
	int CursorSize() { return queued; }
	int FindFreeSlotForTradeItem(const EQ::ItemInstance *inst) {
		assert(inst->GetItem()->Size == 3);
		return slots[23] ? 33 : 23;
	}
};
struct Trade { bool With() const { return true; } };
struct Client {
	Inventory m_inv;
	bool client_data_loaded = true, m_pet_armor_transfer_valid = true;
	bool auto_attack = false, earned = true, legal_class = true;
	Trade *trade = nullptr;
	int moves = 0, messages = 0, level = 50;
	bool IsZoning() { return false; } bool IsDead() { return false; } bool IsEngaged() { return false; }
	int GetAggroCount() { return 0; } bool IsCasting() { return false; } bool IsAIControlled() { return false; }
	bool IsStunned() { return false; } bool IsMezzed() { return false; } bool IsFeared() { return false; }
	bool IsLooting() { return false; } int GetTraderID() { return 0; } int GetCustomerID() { return 0; }
	bool GetEngagedWithParcelMerchant() { return false; } bool GetTradeskillObject() { return false; }
	bool IsTrader() { return false; } bool IsBuyer() { return false; }
	bool HasBerserkerTwinGrip() const { return earned; }
	int GetLevel() const { return level; } int GetDeity() const { return 1; }
	bool CanEquipItem(const EQ::ItemData*) const { return legal_class; }
	bool CanUseTwinGripWeapon(const EQ::ItemInstance *inst) const;
	bool HasTwinGripRecoverySpace();
	void QuarantineItemTransfer(const char*) { m_pet_armor_transfer_valid = false; }
	bool IsBerserkerTwinGripEquipped() {
		return earned && CanUseTwinGripWeapon(m_inv.GetItem(13)) && CanUseTwinGripWeapon(m_inv.GetItem(14));
	}
	void ToggleBerserkerTwinGrip(); void ReconcileBerserkerTwinGrip(bool client_update=true);
	void Message(int, const char*) { ++messages; }
	bool MoveTwinGripWeapon(int from, int to, bool) {
		assert(m_inv.GetItem(from) && !m_inv.GetItem(to));
		m_inv.slots[to] = m_inv.slots[from]; m_inv.slots.erase(from); ++moves; return true;
	}
};
// PRODUCTION_METHODS
int main() {
	EQ::ItemInstance primary, secondary, filler;
	Client c;
	auto &slots = c.m_inv.slots;
	slots[13] = &primary; slots[23] = &secondary;
	for (bool *allow : {&c.earned, &c.legal_class, &c.client_data_loaded, &c.m_pet_armor_transfer_valid,
		&primary.common, &secondary.weapon, &primary.data.two, &secondary.primary}) {
		*allow = false; c.ToggleBerserkerTwinGrip(); assert(c.moves == 0); *allow = true;
	}
	secondary.required = 51; c.ToggleBerserkerTwinGrip(); assert(c.moves == 0); secondary.required = 50;
	primary.data.Deity = 2; c.ToggleBerserkerTwinGrip(); assert(c.moves == 0); primary.data.Deity = 1;
	Trade trade; c.trade = &trade; c.ToggleBerserkerTwinGrip(); assert(c.moves == 0); c.trade = nullptr;
	c.auto_attack = true; c.ToggleBerserkerTwinGrip(); assert(c.moves == 0); c.auto_attack = false;
	filler.data.two = false; slots[14] = &filler; c.ToggleBerserkerTwinGrip(); assert(c.moves == 0); slots.erase(14);
	c.ToggleBerserkerTwinGrip(); assert(c.moves == 1 && slots[14] == &secondary && slots[13] == &primary);
	c.ReconcileBerserkerTwinGrip(false); assert(c.moves == 1);
	slots[23] = &filler; c.ToggleBerserkerTwinGrip(); assert(c.moves == 1);
	c.earned = false; c.ReconcileBerserkerTwinGrip(); assert(c.moves == 2 && slots[33] == &secondary);
	slots.erase(23); slots[14] = slots[33]; slots.erase(33);
	c.ToggleBerserkerTwinGrip(); assert(c.moves == 3 && slots[23] == &secondary);
	slots[14] = &secondary; slots[23] = &filler; c.m_inv.queued = 1; slots[332] = &filler;
	assert(!c.HasTwinGripRecoverySpace()); slots.erase(332); assert(c.HasTwinGripRecoverySpace());
	c.m_inv.queued = 10; assert(!c.HasTwinGripRecoverySpace()); c.ReconcileBerserkerTwinGrip();
	assert(!c.m_pet_armor_transfer_valid && c.moves == 3 && slots[14] == &secondary);
}
