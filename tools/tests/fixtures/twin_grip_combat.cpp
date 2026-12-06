#include "common/berserker_twin_grip_aa.h"
#include <algorithm>
#include <array>
#include <cassert>

namespace EQ {
namespace invslot { enum { slotRange = 11, slotPrimary = 13, slotSecondary = 14 }; }
namespace item { enum { ItemType2HSlash=1, ItemType2HBlunt=4, ItemTypeBow=5, ItemTypeLargeThrowing=19, ItemTypeMartial=45, ItemType2HPiercing=35 }; }
namespace skills { enum { SkillDualWield=22 }; }
struct ItemData {
	int ItemType=item::ItemType2HSlash, Damage=10, Delay=20, Deity=0;
	bool allowed=true, common=true;
	bool IsClassCommon() const { return common; }
	bool IsType2HWeapon() const {
		return ItemType==item::ItemType2HSlash || ItemType==item::ItemType2HBlunt || ItemType==item::ItemType2HPiercing;
	}
};
struct ItemInstance {
	ItemData item;
	bool primary_slot=true;
	int required_level=0;
	const ItemData* GetItem() const { return &item; }
	bool IsWeapon() const { return item.Damage && item.Delay; }
	bool IsClassCommon() const { return item.IsClassCommon(); }
	bool IsEquipable(int slot) const { return primary_slot && slot==invslot::slotPrimary; }
	bool IsSlotAllowed(int slot) const { return IsEquipable(slot); }
	int GetItemRequiredLevel(bool augments) const { assert(augments); return required_level; }
};
}
namespace Deity { int GetBitmask(int deity) { return deity; } }
namespace Class { enum { Monk=7, Beastlord=15, Berserker=16, MonkGM=27, BeastlordGM=35 }; }
namespace Rules { constexpr int MinHastedDelay=100, QuiverHasteCap=100; }
#define RuleI(category,name) Rules::name
#define RuleB(category,name) true

struct Timer {
	int ms=0;
	bool Enabled() const { return ms>0; }
	void SetAtTrigger(int delay,bool,bool=false) { ms=delay; }
	void Disable() { ms=0; }
};
struct Zone {
	struct Random { int roll=1; int Int(int lo,int hi) { assert(lo==1 && hi==375); return roll; } } random;
} fixture_zone, *zone=&fixture_zone;
struct Inventory {
	std::array<EQ::ItemInstance*,15> slots{};
	EQ::ItemInstance* GetItem(int slot) const { return slots.at(slot); }
};
struct Mob {
	int class_=Class::Berserker, held2=0, held3=0, level=50, skill=0, haste=100, earned=1, usable=1;
	bool m_multiclass_state_valid=true, valid_aa=true, player=true;
	Inventory inv;
	struct Bonuses { int HundredHands=0, Ambidexterity=0, DualWieldChance=0; } aabonuses,spellbonuses,itembonuses;
	Timer attack_timer, attack_dw_timer, ranged_timer;
	const Mob* CastToClient() const { return this; }
	bool IsClient() const { return player; }
	bool IsMulticlassMember(int cls) const { return class_==cls || held2==cls || held3==cls; }
	bool HasValidEarnedAAState() const { return valid_aa; }
	int GetEarnedAACount(int rank) const { assert(rank==NightcapTwinGrip::Rank); return earned; }
	int GetAAByAAID(int family) const { assert(family==NightcapTwinGrip::Family); return usable; }
	int GetLevel() const { return level; }
	int GetSkill(int) const { return skill; }
	bool HasSkill(int) const { return skill>0; }
	int GetDeity() const { return 1; }
	const Inventory& GetInv() const { return inv; }
	bool CanEquipItem(const EQ::ItemData* item) const { return item->allowed; }
	int GetHaste() const { return haste; }
	int GetHandToHandDelay() const { return 35; }
	int GetQuiverHaste(int) const { return 0; }
	void SetDualWieldingSameDelayWeapons(int) {}
	bool HasBerserkerTwinGrip() const;
	bool IsBerserkerTwinGripEquipped() const;
	bool CanUseTwinGripWeapon(const EQ::ItemInstance*) const;
	bool CanThisClassDualWield() const;
	bool CheckDualWield();
	void SetAttackTimer();
};
using Client=Mob;
// The native timer truncates fractional milliseconds after haste.
#ifdef _MSC_VER
#pragma warning(push)
#pragma warning(disable:4244)
#endif
// NATIVE METHODS
#ifdef _MSC_VER
#pragma warning(pop)
#endif

int accepted_rolls(Client& player)
{
	int hits=0;
	for (int roll=1; roll<=375; ++roll) {
		zone->random.roll=roll;
		hits+=player.CheckDualWield();
	}
	return hits;
}

int main()
{
	Client p;
	EQ::ItemInstance main, off;
	main.item.Delay=40;
	off.item.Delay=60;
	p.inv.slots[EQ::invslot::slotPrimary]=&main;
	p.inv.slots[EQ::invslot::slotSecondary]=&off;
	for (int type : {1,4,35}) for (int other : {1,4,35}) {
		main.item.ItemType=type;
		off.item.ItemType=other;
		assert(p.CanThisClassDualWield());
		p.SetAttackTimer();
		assert(p.attack_timer.ms==4000 && p.attack_dw_timer.ms==6000);
	}
	assert(accepted_rolls(p)==50);
	p.level=1;
	assert(p.HasBerserkerTwinGrip() && p.CanThisClassDualWield());
	p.SetAttackTimer();
	assert(p.attack_dw_timer.ms==6000 && accepted_rolls(p)==1);
	off.required_level=2;
	assert(!p.CanThisClassDualWield());
	off.required_level=0;
	p.level=50;
	p.class_=3;
	p.held3=Class::Berserker;
	p.held2=9;
	p.skill=200;
	p.haste=200;
	p.SetAttackTimer();
	assert(p.attack_timer.ms==2000 && p.attack_dw_timer.ms==3000 && accepted_rolls(p)==250);
	p.aabonuses.Ambidexterity=10;
	p.spellbonuses.DualWieldChance=20;
	assert(accepted_rolls(p)==312);
	auto disabled=[&] {
		assert(!p.CanThisClassDualWield());
		p.SetAttackTimer();
		assert(!p.attack_dw_timer.Enabled() && p.attack_timer.Enabled());
	};
	p.held3=0; disabled(); p.held2=Class::Berserker;
	p.earned=0; disabled(); p.earned=1;
	p.usable=0; disabled(); p.usable=1;
	p.valid_aa=false; disabled(); p.valid_aa=true;
	p.m_multiclass_state_valid=false; disabled(); p.m_multiclass_state_valid=true;
	p.level=1; assert(p.CanThisClassDualWield());
	for (auto* item : {&main,&off}) {
		item->item.ItemType=0; disabled(); item->item.ItemType=4;
		item->item.Deity=2; disabled(); item->item.Deity=0;
		item->item.allowed=false; disabled(); item->item.allowed=true;
		item->primary_slot=false; disabled(); item->primary_slot=true;
		item->required_level=2; disabled(); item->required_level=0;
	}
	p.inv.slots[EQ::invslot::slotSecondary]=nullptr; disabled();
	p.inv.slots[EQ::invslot::slotSecondary]=&off;
	p.inv.slots[EQ::invslot::slotPrimary]=nullptr; disabled();
}
