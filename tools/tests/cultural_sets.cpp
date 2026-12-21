// Compile as C++17. The production header owns both counting and awards.
#include "../../server-mods/code/zone/cultural_sets.h"
#include <array>
#include <cassert>
#include <iostream>
#include <set>
#include <tuple>
using namespace CulturalArmor;

struct Item {
	unsigned id=0, Deity=0, Slots=0, required=0;
	bool common=true, allowed=true;
	unsigned GetID() const {return id;}
	bool IsClassCommon() const {return common;}
	const Item* GetItem() const {return this;}
	unsigned GetItemRequiredLevel(bool) const {return required;}
};
struct Player {
	std::array<Item, 40> gear{};
	unsigned mask=256, level=50;
	int hp=300, healed=0;
	std::string cooldown;
	unsigned GetLevel() const {return level;}
	unsigned GetDeityBit() const {return mask;}
	bool CanEquipItem(const Item* i) const {return i->allowed;}
	Player& GetInv() {return *this;}
	const Item* GetItem(int n) const {return gear[n].id ? &gear[n] : nullptr;}
	int GetHP() const {return hp;}
	int GetMaxHP() const {return 500;}
	std::string GetEntityVariable(const std::string&) const {return cooldown;}
	void SetEntityVariable(const std::string&,const std::string& v){cooldown=v;}
	void HealDamage(int n){healed+=n;}
};
struct Stats {
	int HP=0,Mana=0,ATK=0,AC=0,HealAmt=0,SpellDmg=0,HPRegen=0,ManaRegen=0,
		STR=0,HeroicSTR=0,STRCapMod=0,CriticalDoTChance=0,CriticalHealChance=0,MeleeLifetap=0;
	auto key() const {return std::make_tuple(HP,Mana,ATK,AC,HealAmt,SpellDmg,HPRegen,ManaRegen,HeroicSTR,CriticalDoTChance,CriticalHealChance,MeleeLifetap);}
};
Stats calc(unsigned m,unsigned n,int level=50) {
	Stats b;
	Apply(b,m,n,level);
	assert(b.STR==b.HeroicSTR && b.STRCapMod==b.HeroicSTR);
	return b;
}
int main() {
	static_assert(std::size(pieces)==615 && std::size(sets)==15);
	std::set<decltype(Stats{}.key())> unique;
	unsigned last=0;
	for (auto piece : pieces) {
		assert(piece.id>last && Find(piece.mask));
		last=piece.id;
		Player p;
		p.mask=piece.mask;
		Item item{piece.id,p.mask,piece.slots};
		for (int slot=0;slot<40;slot++) {
			p.gear[slot]=item;
			assert(Count(p)==(slot<22 && (piece.slots & (1u<<slot)) ? 1u : 0u));
			p.gear[slot]={};
		}
	}
	for (auto& s : sets) {
		Player p;
		p.mask=s.mask;
		for (auto x : pieces) {
			if (x.mask!=s.mask) continue;
			for (int k=0;k<21;k++) if (x.slots & (1u<<k)) p.gear[k]={x.id,x.mask,x.slots};
		}
		assert(Count(p)==12);
		for (unsigned j=1;j<=12;j++) {
			auto one=calc(p.mask,j-1),two=calc(p.mask,j);
			bool change=j<=8 && j%2==0 && !(s.mask==256 && j==8);
			assert((one.key()!=two.key())==change);
			assert(calc(p.mask,j).key()==two.key());
		}
		assert(unique.insert(calc(p.mask,8).key()).second);
	}
	Player c;
	for (auto x : pieces) if (x.mask==256 && x.id<623420) {
		for (int i : {2,3,5,6,7,8,9,10,20}) if (x.slots & (1u<<i)) c.gear[i]={x.id,x.mask,x.slots};
	}
	assert(Count(c)==8);
	c.gear[10].id=623881;
	assert(Count(c)==8);
	c.gear[22]=c.gear[20];
	c.gear[20].id=23414; assert(Count(c)==7);
	c.gear[20].id=623414; c.gear[20].allowed=false; assert(Count(c)==7);
	c.gear[20].allowed=true; c.gear[20].required=51; assert(Count(c)==7);
	c.gear[20].required=0; c.gear[20].Deity=64; assert(Count(c)==7);
	c.gear[20]=c.gear[22]; c.gear[20].id=623390; assert(Count(c)==7);
	c.gear[20]=c.gear[22]; c.gear[20].common=false; assert(Count(c)==7);
	c.gear[20]=c.gear[22];
	for (unsigned m : {0u,1u,64u,~0u}) {c.mask=m; assert(!Count(c));}
	c.mask=256;
	auto b=calc(256,8);
	assert(b.HP==50 && b.Mana==50 && b.HeroicSTR==10 && b.HealAmt==15 && b.ManaRegen==2 && b.HPRegen==2);
	assert(calc(256,8,1).HP==1 && calc(256,8,1).HPRegen==0);
	assert(calc(2048,8).ATK==40 && calc(2,8).CriticalDoTChance==3 && calc(64,8).MeleeLifetap==1);
	int rolls=0;
	auto yes=[&](int n){assert(n==6); ++rolls;return true;};
	assert(!Valor(c,100u,[](int){return false;}));
	c.hp=0; assert(!Valor(c,100u,yes));
	c.hp=500; assert(!Valor(c,100u,yes));
	c.hp=300;
	c.gear[20]={}; assert(!Valor(c,100u,yes));
	c.gear[20]=c.gear[22]; assert(Valor(c,100u,yes) && c.healed==100);
	c.gear[20]={}; c.gear[20]=c.gear[22]; assert(!Valor(c,12099u,yes));
	assert(Valor(c,12100u,yes) && c.healed==200 && rolls==2);
	c.cooldown=std::to_string(UINT32_MAX-1000u);
	assert(!Valor(c,500u,yes));
	assert(Valor(c,12000u,yes));
	std::cout<<"PASS 615 identities x 40 slots, 15 profiles, cumulative thresholds, controls and cooldown\n";
}
