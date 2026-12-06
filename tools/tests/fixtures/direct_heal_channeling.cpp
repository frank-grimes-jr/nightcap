#include "common/spell_class_catalog.h"
#include "common/nightcap_melee.h"
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <initializer_list>
using uint16=uint16_t;using uint32=uint32_t;
constexpr uint16 SPELL_UNKNOWN=65535;
constexpr int EFFECT_COUNT=12;
namespace Class { constexpr int Bard=8; }
namespace SpellEffect { enum { CurrentHP=0,CurrentHPOnce=79,CompleteHeal=101,PercentalHeal=147,
 DiseaseCounter=35,PoisonCounter=36,CurseCounter=116,CorruptionCounter=369 }; }
namespace EQ {
template<typename T> bool ValueWithin(T n,int a,int b){return n>=a&&n<=b;}
namespace spells { enum class CastingSlot:uint32 { Gem1=0,MaxGems=12,Item=22,Discipline=23,AltAbility=255 }; }
namespace skills { enum SkillType:int { Skill1HBlunt=0,SkillAbjuration=4,SkillArchery=7,SkillBackstab=8,SkillBash=10,
 SkillChanneling=13,SkillDragonPunch=21,SkillEagleStrike=23,SkillFlyingKick=26,SkillHandtoHand=28,
 SkillKick=30,SkillRoundKick=38,SkillThrowing=51,SkillTigerClaw=52,SkillFrenzy=74 }; }
}
struct Spell {
 bool valid=false,beneficial=true,is_discipline=false,combat=false,uninterruptable=false;
 uint32 buff_duration=0,buff_duration_formula=0;uint16 recourse_link=0;
 std::array<int,12> effect_id{},base_value{};
 Spell(){effect_id.fill(254);}
};
std::array<Spell,65536> spells;
bool IsValidSpell(uint32 id){return id<spells.size()&&spells[id].valid;}
bool IsBeneficialSpell(uint16 id){return IsValidSpell(id)&&spells[id].beneficial;}
bool IsCombatSkill(uint16 id){return spells[id].combat;}
bool IsBlankSpellEffect(uint16 id,int slot){return spells[id].effect_id[slot]==254;}
bool enabled=true;
#define RuleB(c,n) enabled
#define RuleI(c,n) 0
#define LogSpells(...) ((void)0)
#define LogCombat(...) ((void)0)
#define MessageString(...) ((void)0)
namespace Chat { constexpr int Spells=0; }
namespace PlayerState { constexpr int Stunned=0; }
namespace NightcapTHJ { constexpr int DimensionalShielding=1; }
constexpr int OTHER_REGAIN_CAST=0;
struct EntityList { template<class... T> void MessageCloseString(T...){} } entity_list;
struct Random { int integer=99;float real=99;int Int(int,int){return integer;}float Real(int,int){return real;} };
struct Zone {Random random;} zone_instance;Zone*zone=&zone_instance;
// HELPER
struct Mob {
 bool client=true,bot=false,shield=false,stunned=false;int interrupted=0,landed=0,attacked_count=0,pp_reads=0;
 uint16 casting_spell_id=0,bardsong=0;uint32 casting_spell_aa_id=0,casting_spell_inventory_slot=0xFFFFFFFF;
 EQ::spells::CastingSlot casting_spell_slot=EQ::spells::CastingSlot::Gem1;
 struct Profile {std::array<uint16,12> mem_spells{};} profile;
 struct Bonuses {int ChannelChanceItems=0,ChannelChanceSpells=0,PersistantCasting=0;} spellbonuses,itembonuses,aabonuses;
 struct Timer {uint32 remaining=0;uint32 GetRemainingTime(){return remaining;}void Start(int d){remaining=d;}} stunned_timer;
 float x=0,y=0;int skill=0;
 bool IsClient(){return client;}bool IsCasting(){return casting_spell_id!=0;}bool IsOfClientBot(){return client||bot;}
 Mob*CastToClient(){assert(client);return this;}Profile&GetPP(){++pp_reads;return profile;}
 float GetX(){return x;}float GetY(){return y;}float GetSpellX(){return 0;}float GetSpellY(){return 0;}
 int GetSkill(int){return skill;}bool FindBuff(int){return shield;}const char*GetCleanName(){return "probe";}
 void SendAddPlayerState(int){}
 void InterruptSpell(uint16=0){++interrupted;casting_spell_id=0;}
 void Stun(int duration);
 void Start(uint16 id){*this=Mob{};casting_spell_id=id;profile.mem_spells[0]=id;}
 void Hit(Mob*attacker,EQ::skills::SkillType skill_used=EQ::skills::Skill1HBlunt,
          uint16 spell_id=SPELL_UNKNOWN,bool iBuffTic=false,bool failed_bash=false,bool actual_stun=false){
  const bool FromDamageShield=skill_used==EQ::skills::SkillAbjuration;
  // PREDICATE
  if(actual_stun)Stun(1000);
  if(failed_bash){
   // BASH
  }
  if(!IsValidSpell(spell_id)){
   // HIT
  }
 }
 void Finish(){
  if(!IsCasting())return;
  uint16 spell_id=casting_spell_id;bool IsFromItem=false;bool regain_conc=false;
  // CHANNEL
  (void)regain_conc;++landed;casting_spell_id=0;
 }
};
// STUN
static void heal(uint16 id){spells[id]=Spell{};spells[id].valid=true;spells[id].effect_id[0]=0;spells[id].base_value[0]=140;}
int main(){
 const bool baseline=
 // BASELINE
 ;
 for(uint16 id:{uint16(12),uint16(15),uint16(17),uint16(200),uint16(13),uint16(135),uint16(353),uint16(1518),uint16(3465),uint16(1413),uint16(7),uint16(62000)})heal(id);
 Mob attacker,c;
 // All ordinary melee weapon skills, including 2HPiercing, and melee abilities.
 for(int skill:{0,1,2,3,28,36,77,8,10,21,23,26,30,38,52,74}){
  for(uint16 id:{uint16(12),uint16(15),uint16(17),uint16(200),uint16(13),uint16(135),uint16(353),uint16(1518),uint16(3465)}){
   assert(IsMeleeProtectedDirectHeal(id));c.Start(id);
   for(int hit=0;hit<20;++hit)c.Hit(&attacker,static_cast<EQ::skills::SkillType>(skill));
   assert(c.attacked_count==(baseline?20:0));c.Finish();assert(c.landed==(baseline?0:1));
  }
 }
 // Cure-bearing pet heals qualify; positive counters and damaging hybrids do not.
 spells[353].effect_id[1]=35;spells[353].base_value[1]=-10;assert(IsMeleeProtectedDirectHeal(353));
 spells[353].base_value[1]=10;assert(!IsMeleeProtectedDirectHeal(353));heal(353);
 spells[15].effect_id[1]=79;spells[15].base_value[1]=-10;assert(!IsMeleeProtectedDirectHeal(15));heal(15);
 spells[15].effect_id[1]=232;assert(!IsMeleeProtectedDirectHeal(15));heal(15);
 // Every eligibility exclusion retains the shipping interruption result.
 for(int control=0;control<13;++control){
  heal(15);c.Start(15);enabled=true;
  switch(control){
   case 0:enabled=false;break;case 1:c.client=false;break;case 2:c.client=false;c.bot=true;break;
   case 3:c.casting_spell_slot=EQ::spells::CastingSlot::Item;break;
   case 4:c.casting_spell_slot=EQ::spells::CastingSlot::AltAbility;c.casting_spell_aa_id=99;break;
   case 5:c.casting_spell_inventory_slot=22;break;case 6:c.profile.mem_spells[0]=17;break;
   case 7:spells[15].buff_duration=4;break;case 8:spells[15].buff_duration_formula=4;break;
   case 9:spells[15].recourse_link=5573;break;case 10:spells[15].beneficial=false;break;
   case 11:spells[15].is_discipline=true;break;case 12:spells[15].combat=true;break;
  }
  c.Hit(&attacker);c.Finish();assert(c.interrupted==1&&c.landed==0);
 }
 enabled=true;heal(15);
 for(uint16 id:{uint16(7),uint16(62000)}){assert(!IsMeleeProtectedDirectHeal(id));c.Start(id);c.Hit(&attacker);c.Finish();assert(c.interrupted==1);}
 // No speculative inventory reads for invalid/AA/item casting slots.
 for(uint32 slot:{12u,22u,23u,255u,0xFFFFFFFFu}){
  c.Start(15);c.casting_spell_slot=static_cast<EQ::spells::CastingSlot>(slot);c.Hit(&attacker);assert(c.pp_reads==0);
 }
 // Failed-stun bash is melee disruption; actual stun keeps native interruption.
 c.Start(15);c.Hit(&attacker,EQ::skills::SkillBash,SPELL_UNKNOWN,false,true);c.Finish();assert(c.landed==(baseline?0:1));
 c.Start(15);c.Hit(&attacker,EQ::skills::SkillBash,SPELL_UNKNOWN,false,false,true);c.Finish();assert(c.stunned&&c.interrupted==1&&c.landed==0);
 // Movement still uses the actual native Channeling block, with or without hits.
 for(bool hits:{false,true}){c.Start(15);c.x=10;if(hits)c.Hit(&attacker);c.Finish();assert(c.interrupted==1&&c.landed==0);}
 // One unit of movement leaves 30 - 25 = 5% at skill zero. A melee
 // hit lowers baseline to 3%; candidate retains the same movement-only 5%.
 for(float roll:{2.0f,4.0f,6.0f}){
  for(bool hits:{false,true}){
   zone->random.real=roll;c.Start(15);c.x=1;
   if(hits)c.Hit(&attacker);
   c.Finish();const float chance=baseline&&hits?3.0f:5.0f;
   assert(c.landed==(roll<=chance?1:0));
   assert(c.interrupted==(roll>chance?1:0));
  }
 }
 zone->random.real=99;
 c.Start(15);c.Hit(&attacker);c.InterruptSpell();c.Finish();assert(c.landed==0);
 // Ranged, environment, self, invalid-programmatic and tick damage are unchanged.
 for(int control=0;control<6;++control){
  c.Start(15);
  if(control==0)c.Hit(nullptr);
  if(control==1)c.Hit(&c);
  if(control==2)c.Hit(&attacker,EQ::skills::SkillArchery);
  if(control==3)c.Hit(&attacker,EQ::skills::SkillThrowing);
  if(control==4)c.Hit(&attacker,EQ::skills::Skill1HBlunt,0);
  if(control==5)c.Hit(&attacker,EQ::skills::Skill1HBlunt,SPELL_UNKNOWN,true);
  c.Finish();assert(c.interrupted==1&&c.landed==0);
 }
 // Hostile spell damage does not enter native melee Channeling even before fix.
 c.Start(15);c.Hit(&attacker,EQ::skills::SkillAbjuration,17);c.Finish();assert(c.landed==1);
 return 0;
}
