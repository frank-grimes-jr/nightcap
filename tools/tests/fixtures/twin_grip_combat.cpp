#include "common/berserker_twin_grip_aa.h"
#include <algorithm>
#include <array>
#include <cassert>

namespace EQ {
namespace invslot { enum { slotRange = 11, slotPrimary = 13, slotSecondary = 14 }; }
namespace item { enum { ItemType1HSlash=0, ItemType2HSlash=1, ItemType1HPiercing=2, ItemType1HBlunt=3, ItemType2HBlunt=4, ItemTypeBow=5, ItemTypeLargeThrowing=19, ItemTypeMartial=45, ItemType2HPiercing=35 }; }
namespace skills { enum SkillType { Skill1HSlashing, Skill2HSlashing, Skill1HPiercing, Skill1HBlunt, Skill2HBlunt, Skill2HPiercing, SkillHandtoHand, SkillDualWield=22 }; }
namespace versions { enum class ClientVersion { RoF2 }; }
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
#define Log(...) ((void)0)
enum { anim1HWeapon=1, anim1HPiercing, anim2HWeapon, anim2HSlashing, animDualWield, animHand2Hand };

struct Timer {
	int ms=0;
	bool Enabled() const { return ms>0; }
	void SetAtTrigger(int delay,bool,bool=false) { ms=delay; }
	void Disable() { ms=0; }
};
struct Zone {
	struct Random {
		int roll=1;
		int Int(int lo,int hi) { assert(lo==1 && hi==375); return roll; }
		bool Roll(int chance) { assert(chance==50); return roll<=chance; }
	} random;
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
	unsigned GetAAClassMask() const { return (1u<<class_) | (1u<<held2) | (1u<<held3); }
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
	int same_delay=0, animation=0;
	void SetDualWieldingSameDelayWeapons(int value) { same_delay=value; }
	int GetDualWieldingSameDelayWeapons() const { return same_delay; }
	bool IsNPC() const { return !player; }
	EQ::versions::ClientVersion ClientVersion() const { return EQ::versions::ClientVersion::RoF2; }
	void DoAnim(int type,int,bool) { animation=type; }
	EQ::skills::SkillType AttackAnimation(int, const EQ::ItemInstance*, EQ::skills::SkillType=EQ::skills::SkillHandtoHand);
	int MaxSkill(int id,int cls,int at_level) const {
		assert(id==EQ::skills::SkillDualWield && cls==Class::Monk && at_level==level);
		return std::min(252, 7*level+5);
	}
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
	using namespace EQ::skills;
	using namespace EQ::invslot;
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
		const auto skill_for=[](int t) { return t==1 ? Skill2HSlashing : t==4 ? Skill2HBlunt : Skill2HPiercing; };
		assert(p.AttackAnimation(slotPrimary,&main)==skill_for(type));
		assert(p.animation==(type==35 ? anim1HPiercing : anim1HWeapon));
		assert(p.AttackAnimation(slotSecondary,&off)==skill_for(other));
		assert(p.animation==animDualWield);
	}
	// Check every roll across the live Classic level range, including the cap.
	for (p.level=1; p.level<=50; ++p.level) {
		assert(accepted_rolls(p)==std::min(252,7*p.level+5)+p.level && p.skill==0);
	}
	p.level=50;
	assert(accepted_rolls(p)==302 && p.skill==0);
	p.earned=0;
	assert(accepted_rolls(p)==50);
	assert(p.AttackAnimation(slotPrimary,&main)==Skill2HPiercing && p.animation==anim2HWeapon);
	p.earned=1;
	off.item.Delay=40;
	p.SetAttackTimer();
	assert(p.same_delay==1);
	p.AttackAnimation(slotPrimary,&main);
	assert(p.animation==anim1HPiercing);
	p.AttackAnimation(slotSecondary,&off);
	zone->random.roll=1;
	p.AttackAnimation(slotPrimary,&main);
	assert(p.animation==animDualWield);
	off.item.Delay=60;
	p.level=1;
	assert(p.HasBerserkerTwinGrip() && p.CanThisClassDualWield());
	p.SetAttackTimer();
	assert(p.attack_dw_timer.ms==6000 && accepted_rolls(p)==13);
	// Reproduce the reported 45/50 pair at level 2 with no trained skill.
	p.level=2;
	main.item.ItemType=off.item.ItemType=EQ::item::ItemType2HSlash;
	main.item.Delay=45; off.item.Delay=50;
	p.SetAttackTimer();
	assert(p.attack_timer.ms==4500 && p.attack_dw_timer.ms==5000);
	assert(p.AttackAnimation(slotPrimary,&main)==Skill2HSlashing && p.animation==anim1HWeapon);
	assert(p.AttackAnimation(slotSecondary,&off)==Skill2HSlashing && p.animation==animDualWield);
	assert(accepted_rolls(p)==21 && p.skill==0);
	p.aabonuses.Ambidexterity=10;
	p.spellbonuses.DualWieldChance=20;
	assert(accepted_rolls(p)==37);
	p.aabonuses.Ambidexterity=p.spellbonuses.DualWieldChance=0;
	p.level=10; assert(accepted_rolls(p)==85);
	p.level=20; assert(accepted_rolls(p)==165);
	p.level=1;
	main.item.Delay=40; off.item.Delay=60;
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
	assert(p.attack_timer.ms==2000 && p.attack_dw_timer.ms==3000 && accepted_rolls(p)==302);
	assert(p.skill==200);
	p.skill=260;
	assert(accepted_rolls(p)==310);
	p.skill=200;
	p.aabonuses.Ambidexterity=10;
	p.spellbonuses.DualWieldChance=20;
	assert(accepted_rolls(p)==374);
	p.aabonuses.Ambidexterity=p.spellbonuses.DualWieldChance=0;
	auto disabled=[&] {
		assert(!p.CanThisClassDualWield());
		assert(accepted_rolls(p)==p.skill+p.level);
		p.SetAttackTimer();
		assert(!p.attack_dw_timer.Enabled() && p.attack_timer.Enabled());
	};
	p.held3=0; disabled();
	assert(!p.IsMulticlassMember(Class::Berserker) && !p.HasBerserkerTwinGrip());
	p.held2=Class::Berserker;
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
	p.inv.slots[slotPrimary]=&main;
	main.item.ItemType=off.item.ItemType=EQ::item::ItemType1HSlash;
	p.skill=0;
	assert(!p.CanThisClassDualWield() && accepted_rolls(p)==1);
	p.skill=70;
	assert(p.CanThisClassDualWield() && accepted_rolls(p)==71);
	assert(p.AttackAnimation(slotPrimary,&main)==Skill1HSlashing && p.animation==anim1HWeapon);
	p.inv.slots[slotSecondary]=nullptr;
	main.item.ItemType=EQ::item::ItemType2HSlash;
	assert(p.AttackAnimation(slotPrimary,&main)==Skill2HSlashing && p.animation==anim2HSlashing);
	main.item.ItemType=EQ::item::ItemType2HBlunt;
	assert(p.AttackAnimation(slotPrimary,&main)==Skill2HBlunt && p.animation==anim2HWeapon);
}
