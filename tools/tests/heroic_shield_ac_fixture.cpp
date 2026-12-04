// The functions under test are inserted verbatim by test_heroic_shield_ac.py.
// Dependencies here are deterministic inputs, not replacements for AC formulas.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string>
using uint8 = uint8_t;
using int32 = int32_t;
using int64 = int64_t;
bool rule_NightcapTHJBehaviors = true;
bool rule_HeroicStatsUseDataBucketsToScale = false;
int rule_LevelToStopACTwinkControl = 50;
float rule_HeroicStrengthMultiplier = 1.0f;
#define RuleB(category, name) rule_##name
#define RuleI(category, name) rule_##name
#define RuleR(category, name) rule_##name
#define LogCombatDetail(...) ((void)0)
namespace Class { constexpr int Necromancer=11, Enchanter=14; }
namespace HeroicBonusBucket {
const std::string StrShieldAC="ac", StrMeleeDamage="damage", StrMaxEndurance="end", StrEnduranceRegen="regen";
}
namespace EQ {
namespace invslot { constexpr int slotSecondary=14; }
namespace invaug { constexpr int SOCKET_BEGIN=0, SOCKET_END=5; }
namespace skills { constexpr int SkillDefense=0; }
namespace item { enum { ItemTypeShield=8, ItemTypeFood=14, ItemTypeDrink=15 }; }
template<class T> bool ValueWithin(T x,T low,T high) { return x>=low && x<=high; }
struct ItemData { int AC=0, ItemType=item::ItemTypeShield; bool equippable=true; };
struct ItemInstance {
 ItemData data; bool common=true, null_data=false; int id=1, augment_type=0, required=0, recommended=0;
 std::array<const ItemInstance*,6> augments{};
 bool IsClassCommon() const { return common; }
 int GetID() const { return id; }
 int GetAugmentType() const { return augment_type; }
 const ItemData* GetItem() const { return null_data ? nullptr : &data; }
 int GetItemRequiredLevel(bool aggregate) const {
  int n=required; if(aggregate) for(auto a:augments) if(a) n=std::max(n,a->required); return n;
 }
 int GetItemRecommendedLevel(bool aggregate) const {
  int n=recommended; if(aggregate) for(auto a:augments) if(a) n=std::max(n,a->recommended); return n;
 }
 int GetItemArmorClass(bool aggregate) const {
  int n=data.AC; if(aggregate) for(auto a:augments) if(a) n+=a->data.AC; return n;
 }
 const ItemInstance* GetAugment(int i) const { return augments.at(i); }
};
}
// Reward membership is an explicit dependency input; actual reward IDs are not
// relevant to this regression and the production classifier is not tested here.
namespace NightcapRaidAug { bool IsReward(int id) { return id==999; } }
struct StatBonuses {
 int AC=0, CombatStability=0, heroic_str_shield_ac=0, heroic_str_melee_damage=0;
 int heroic_max_end=0, heroic_end_regen=0;
};
struct Inventory { const EQ::ItemInstance* secondary=nullptr;
 const EQ::ItemInstance* GetItem(int) const { return secondary; }
};
struct Mob {
 enum Kind { Client, Bot, NPC }; Kind kind=Client;
 StatBonuses itembonuses, spellbonuses, aabonuses; Inventory inventory;
 bool shield_equipped=false; int level=50, heroic=0, softcap=100, defense=0, agility=0, race_ac=0, npc_ac=0, pet_ac=0, cls=1;
 float returns=0.25f, bucket=0.0f;
 bool IsClient() const { return kind==Client; }
 bool IsNPC() const { return kind==NPC; }
 bool IsOfClientBot() const { return kind!=NPC; }
 bool HasShieldEquipped() const { return shield_equipped; }
 Mob* CastToBot() { return this; }
 const Mob* CastToClient() const { return this; }
 bool CanEquipItem(const EQ::ItemData* p) const { return p->equippable; }
 const EQ::ItemInstance* GetBotItem(int) const { return inventory.secondary; }
 Inventory& GetInv() { return inventory; }
 int GetLevel() const { return level; }
 int GetHeroicSTR() const { return heroic; }
 int GetClassRaceACBonus() const { return race_ac; }
 int GetAC() const { return npc_ac; }
 int GetPetACBonusFromOwner() const { return pet_ac; }
 int GetSkill(int) const { return defense; }
 int GetClass() const { return cls; }
 int GetAGI() const { return agility; }
 int GetACSoftcap() const { return softcap; }
 float GetSoftcapReturns() const { return returns; }
 float CheckHeroicBonusesDataBuckets(const std::string&) const { return bucket; }
 int compute_defense() const { return 77; }
 int ACSum(bool skip_caps=false);
 int64 TuneACSum(bool skip_caps=false,int ac_override=0,int add_ac=0);
 int LegacyACSum(bool skip_caps=false);
 int64 LegacyTuneACSum(bool skip_caps=false,int ac_override=0,int add_ac=0);
 int CalcRecommendedLevelBonus(uint8,uint8,int);
 bool CanApplyItemBonuses(const EQ::ItemInstance*,bool,bool,bool) const;
 int GetShieldACBonus();
 void SetHeroicStrBonuses(StatBonuses*);
 // DISPLAY_FUNCTION
};
// EXTRACTED_FUNCTIONS
int assertions=0;
void check(bool value,const char* message) {
 ++assertions; if(!value) { std::cerr<<"FAILED: "<<message<<'\n'; std::exit(1); }
}
int main() {
 EQ::ItemInstance shield, aug; shield.data.AC=20; aug.data.AC=8; aug.augment_type=1;
 shield.augments[0]=&aug;
 const std::array<int,7> stats={0,9,10,19,20,100,250};
 const std::array<int,7> bonuses={0,0,1,1,2,10,25};
 int baseline_failures=0;
 for(int level:{10,30,50,65}) for(int cls:{1,3,11,14}) for(float ret:{0.25f,0.5f})
 for(int item_ac:{30,600}) for(bool equipped:{false,true}) for(bool skip:{false,true}) {
  Mob m; m.level=level; m.cls=cls; m.returns=ret; m.itembonuses.AC=item_ac;
  m.inventory.secondary=equipped?&shield:nullptr; m.shield_equipped=equipped;
  const int zero=m.ACSum(skip);
  for(size_t i=0;i<stats.size();++i) {
   m.heroic=stats[i]; m.itembonuses.heroic_str_shield_ac=0;
   m.SetHeroicStrBonuses(&m.itembonuses);
   check(m.itembonuses.heroic_str_shield_ac==bonuses[i],"actual heroic cache thresholds");
   check(m.ACSum(skip)==zero+bonuses[i],"hard heroic AC applied exactly once after caps");
   check(m.TuneACSum(skip)==m.ACSum(skip),"tuning parity");
   check(m.GetDisplayAC()==1000*(m.ACSum(true)+77)/847,"actual display path");
#ifdef HAVE_BASELINE
   if(i==0) check(m.ACSum(skip)==m.LegacyACSum(skip),"zero heroic legal shield unchanged");
   if(m.LegacyACSum(skip)!=zero+bonuses[i]) ++baseline_failures;
#endif
  }
 }
 for(auto kind:{Mob::Client,Mob::Bot,Mob::NPC}) for(bool enabled:{false,true})
 for(bool equipped:{false,true}) for(bool skip:{false,true}) {
  Mob m; m.kind=kind; m.itembonuses.AC=600; m.itembonuses.heroic_str_shield_ac=25;
  m.shield_equipped=equipped; m.inventory.secondary=equipped?&shield:nullptr;
  rule_NightcapTHJBehaviors=enabled;
#ifdef HAVE_BASELINE
  if(!enabled || kind!=Mob::Client) {
   check(m.ACSum(skip)==m.LegacyACSum(skip),"flag-off/bot/NPC unchanged");
   check(m.TuneACSum(skip)==m.LegacyTuneACSum(skip),"tuning legacy controls unchanged");
  }
#endif
 }
 rule_NightcapTHJBehaviors=true;
 // The cache is already converted into AC units, and must never be divided
 // by ten for a second time. Actual hSTR-to-cache thresholds are tested above.
 for(int cached:stats) {
  Mob cache; cache.itembonuses.AC=600; cache.itembonuses.heroic_str_shield_ac=cached;
  check(cache.ACSum()==275+cached,"cached AC units are added directly");
 }
 for(int stability:{0,50,100}) {
  Mob stable; stable.itembonuses.AC=600; stable.aabonuses.CombatStability=stability;
  stable.defense=200; stable.agility=100; stable.race_ac=10;
  const int zero=stable.ACSum(); stable.itembonuses.heroic_str_shield_ac=25;
  check(stable.ACSum()==zero+25,"stability and defensive inputs do not scale hard AC");
  check(stable.ACSum()==stable.TuneACSum(),"tuning with stability and defense inputs");
 }
 Mob tuning; tuning.itembonuses.AC=30; tuning.itembonuses.heroic_str_shield_ac=25;
 check(tuning.TuneACSum(false,600,0)==300,"tuning AC override preserves hard AC");
 check(tuning.TuneACSum(false,0,570)==300,"tuning added AC preserves hard AC");
 Mob m; m.inventory.secondary=&shield; m.shield_equipped=true;
 check(m.GetShieldACBonus()==28,"raw shield plus legal aug");
 m.spellbonuses.AC=999; m.itembonuses.AC=999;
 check(m.GetShieldACBonus()==28,"spell and worn AC do not enter protected component");
 shield.data.AC=1; aug.data.AC=1; shield.recommended=60; m.level=30;
 check(m.GetShieldACBonus()==2,"host recommendation rounds each component 1+1=2");
 check(m.CalcRecommendedLevelBonus(30,60,shield.GetItemArmorClass(true))==1,"old aggregate rounding is 1");
 shield.recommended=0; shield.data.AC=20; aug.data.AC=8; m.level=50;
 aug.augment_type=0; check(m.GetShieldACBonus()==20,"nonaugment rejected from socket");
 aug.augment_type=1; aug.data.equippable=false; check(m.GetShieldACBonus()==20,"invalid augment class");
 aug.data.equippable=true; aug.id=999; check(m.GetShieldACBonus()==20,"misplaced raid reward rejected");
 aug.id=1; shield.id=999; check(m.GetShieldACBonus()==0,"standalone reward cannot act as shield");
 shield.id=1; shield.required=51; check(m.GetShieldACBonus()==0,"required level shield rejected");
 shield.required=0; aug.required=51; check(m.GetShieldACBonus()==0,"aggregated required level rejected");
 aug.required=0; shield.data.equippable=false; check(m.GetShieldACBonus()==0,"class-ineligible shield rejected");
 shield.data.equippable=true; shield.data.ItemType=1; check(m.GetShieldACBonus()==0,"secondary nonshield rejected");
 shield.data.ItemType=EQ::item::ItemTypeShield;
 m.itembonuses.AC=600; m.spellbonuses.AC=0;
 shield.data.equippable=false;
 check(m.ACSum()==275,"ineligible shield provides no cap extension with stale equipment flag");
#ifdef HAVE_BASELINE
 check(m.LegacyACSum()==296,"shipping ineligible shield cap leak reproduced");
#endif
 shield.data.equippable=true;
 check(!m.CanApplyItemBonuses(nullptr,false,false,false),"null item");
 shield.common=false; check(!m.CanApplyItemBonuses(&shield,false,false,false),"noncommon item"); shield.common=true;
 shield.null_data=true; check(!m.CanApplyItemBonuses(&shield,false,false,false),"null item data"); shield.null_data=false;
 check(!m.CanApplyItemBonuses(&shield,false,false,true),"ammo denied");
 shield.data.equippable=false;
 check(m.CanApplyItemBonuses(&shield,false,true,false),"tribute class exception preserved");
 shield.data.ItemType=EQ::item::ItemTypeFood;
 check(m.CanApplyItemBonuses(&shield,false,false,false),"food exception preserved");
 shield.data.ItemType=EQ::item::ItemTypeDrink;
 check(m.CanApplyItemBonuses(&shield,false,false,false),"drink exception preserved");
 shield.data.ItemType=EQ::item::ItemTypeShield; shield.data.equippable=true;
 m.itembonuses.AC=600; m.spellbonuses.AC=0; m.itembonuses.heroic_str_shield_ac=25;
 for(int i=0;i<20;++i) {
  m.inventory.secondary=&shield; m.shield_equipped=true;
  check(m.ACSum()==321,"repeated equipped calculation stable");
  m.inventory.secondary=nullptr; m.shield_equipped=false;
  check(m.ACSum()==300,"repeated removal stable");
 }
 m.itembonuses.heroic_str_shield_ac=-10; check(m.ACSum()==275,"negative heroic cache cannot penalize player");
 m.heroic=100; m.itembonuses={}; rule_HeroicStrengthMultiplier=1.5f;
 m.SetHeroicStrBonuses(&m.itembonuses); check(m.itembonuses.heroic_str_shield_ac==15,"configured multiplier retained");
 m.itembonuses={}; rule_HeroicStatsUseDataBucketsToScale=true; m.bucket=0.5f;
 m.SetHeroicStrBonuses(&m.itembonuses); check(m.itembonuses.heroic_str_shield_ac==20,"configured bucket retained");
#ifdef HAVE_BASELINE
 check(baseline_failures>0,"shipping baseline fails desired hard AC contract");
#endif
 std::cout<<"PASS "<<assertions<<" assertions; shipping hard-AC mismatches="<<baseline_failures<<'\n';
}
