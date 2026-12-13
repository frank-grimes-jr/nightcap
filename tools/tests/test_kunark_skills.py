"""Compile actual cap, trainer and combat paths against the Dec 12 skill projection."""
import csv
import unittest
from test_gameplay_policies import ROOT, ZONE, function
import test_multiclass_spell_access
from test_multiclass_skill_progression import FIXTURE

COMMON = ZONE.parent / 'common'
ATTACK = (ZONE / 'attack.cpp').read_text()
CLIENT = (ZONE / 'client.cpp').read_text()
SPECIAL = (ZONE / 'special_attacks.cpp').read_text()


class KunarkSkills(unittest.TestCase):
    compile_and_run = test_multiclass_spell_access.SpellAccess.compile_and_run

    def test_caps_and_training(self):
        with (ROOT / 'tools/tests/fixtures/kunark_skill_caps.csv').open() as f:
            rows = list(csv.reader(f))[1:]
        self.assertEqual(len(rows), 603)
        self.assertEqual(sum(int(n)>0 for row in rows for n in row[4:]),6577)
        header = (COMMON / 'skill_caps.h').read_text()
        impl = (COMMON / 'skill_caps.cpp').read_text()
        fixture = FIXTURE[:FIXTURE.index('struct SkillCaps {')].replace('HIGHEST_SKILL=77','HIGHEST_SKILL=77, SkillCount=78')
        fixture = fixture[:fixture.index('enum Rule')] + r"""
#include <functional>
#include <map>
#include <cassert>
using uint64=uint64_t;
namespace Class {constexpr int PLAYER_CLASS_COUNT=16;}
bool IsPlayerClass(int c){return c>=1 && c<=16;}
enum Rule {MaxLevel,SkillCapMaxLevel};
int max_level=60,override_level=-1;
#define RuleI(c,n) (n==MaxLevel?max_level:override_level)
#define LogInfo(...) ((void)0)
struct Database{} db;
struct SkillCapsRepository{
 struct SkillCaps {int class_id,skill_id,level;uint16 cap;};
 static SkillCaps NewEntity(){return {};}
 static std::vector<SkillCaps> &All(Database&){static std::vector<SkillCaps> rows;return rows;}
};
""" + header[header.index('class SkillCaps {'):] + '\n' + '\n'.join(
            line for line in impl.splitlines() if not line.startswith('#include'))
        fixture += r"""
struct Client{
 std::vector<uint8> held;
 uint8 level=50,class_=1;
 auto ClientVersion() const {return EQ::versions::ClientVersion::RoF2;}
 auto GetMulticlassList() const {return held;}
 int GetLevel() const{return level;}
 uint16 MaxSkill(EQ::skills::SkillType) const;
 uint16 MaxSkill(EQ::skills::SkillType,uint8,uint8) const;
};
""" + function(CLIENT,'uint16 Client::MaxSkill(EQ::skills::SkillType skill_id) const') + function(
            CLIENT,'uint16 Client::MaxSkill(EQ::skills::SkillType skill_id,')
        self.compile_and_run(fixture + """
struct Track {uint8 c;int s,start,first;uint16 caps[11];};
constexpr Track tracks[]={
""" + ''.join('{'+','.join(r[:4])+',{'+','.join(r[4:])+'}},\n' for r in rows) + r"""
};
int main(){
 auto *cache=SkillCaps::Instance()->SetContentDatabase(&db);
 auto &records=SkillCapsRepository::All(db);
 static int expected[17][78][11]={};
 for(auto t:tracks){
  for(int l=t.start;l<50;l++) records.push_back({t.c,t.s,l,uint16(t.first && l>=t.first)});
  for(int j=0;j<=10;j++){
   if(50+j>=t.start) records.push_back({t.c,t.s,50+j,t.caps[j]});
   expected[t.c][t.s][j]=t.caps[j];
  }
 }
 cache->LoadSkillCaps();
 int bad=0; Client p;
 for(auto t:tracks){
  auto skill=EQ::skills::SkillType(t.s);
  if(cache->GetSkillTrainLevel(t.c,skill,60)!=t.first)++bad;
 }
 std::cout<<"train mismatches "<<bad<<std::endl;
 for(int c=1;c<=16;c++)for(int s=0;s<78;s++)for(int j=0;j<=10;j++){
  p.level=50+j;auto skill=EQ::skills::SkillType(s);
  for(int k=0;k<3;k++){
   p.held={0,0,0};p.held[k]=c;
   assert(p.MaxSkill(skill)==expected[c][s][j]);
  }
  for(int d=1;d<=16;d++){
   p.held={uint8(d),uint8(c),uint8(17-d)};
   assert(p.MaxSkill(skill)==std::max({expected[c][s][j],expected[d][s][j],expected[17-d][s][j]}));
  }
 }
 auto triple=EQ::skills::SkillType(76);
 for(int c:{3,5}){
  assert(cache->GetSkillCap(c,triple,55).cap==0);
  assert(cache->GetSkillCap(c,triple,56).cap==10);
  assert(cache->GetSkillCap(c,triple,60).cap==50);
 }
 // Sparse maxima must survive classes whose old 8-bit keys collided.
 records={{1,20,50,200},{1,20,60,250},{5,20,50,190}};
 cache->ReloadSkillCaps();
 auto skill=EQ::skills::SkillType(20);
 bool collision=cache->GetSkillCap(5,skill,60).cap!=190;
 std::cout<<"collision "<<collision<<std::endl;
 return bad||collision;
}
""", 'c++20')

    def test_combat(self):
        source=ATTACK
        table=function(source,'const DamageTable &Mob::GetDamageTable(')
        helper=function(source,'static bool UsesMeleeTable(') if 'static bool UsesMeleeTable(' in source else ''
        floor=source[source.index('int extra_mincap = 0;'):source.index('// this has some weird ordering',source.index('int extra_mincap = 0;'))]
        bonus=source[source.index('if (GetLevel() > 54 && UsesMeleeTable'):source.index('Log(Logs::Detail, Logs::Attack, "Damage table applied')]
        frenzy=SPECIAL[SPECIAL.index('case EQ::skills::SkillFrenzy:'):SPECIAL.index('case EQ::skills::SkillFlyingKick:',SPECIAL.index('case EQ::skills::SkillFrenzy:'))]
        self.compile_and_run(r"""
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
using uint8=uint8_t;
namespace Class {enum {Warrior=1,Paladin=3,Ranger,ShadowKnight,Monk=7,Bard,Rogue,Beastlord=15,Berserker};}
namespace EQ::invslot {enum {slotPrimary=13};}
namespace EQ::skills {enum {SkillFrenzy=74,SkillBackstab=8,SkillTripleAttack=76};}
enum class eSpecialAttacks{ChaoticStab};
#define RuleB(c,n) false
#define RuleI(c,n) 100
struct DamageTable{int max_extra,chance,minusfactor;};
struct Zone{struct {int roll=1;int Int(int,int){return roll;}} random;} z,*zone=&z;
struct Mob;
static bool UsesMeleeTable(const Mob&,bool);
struct Mob {
 int cls=12,second=0,third=0,level=50,skill=0;
 bool client=true;
 struct Bonus{int TripleAttackChance=0;} aabonuses,spellbonuses,itembonuses;
 bool IsClient()const{return client;}
 const Mob* CastToClient()const{return this;}
 int GetClass()const{return cls;}
 int GetLevel()const{return level;}
 int GetSkill(int)const{return skill;}
 bool IsMulticlassMember(int c)const{return cls==c||second==c||third==c;}
 bool HasCombatClass(uint8 c)const;
 bool IsWarriorClass()const{return cls==1||cls==3||cls==4||cls==5||cls==7||cls==8||cls==9||cls==15||cls==16;}
 uint8 GetHandToHandClass()const;
 const DamageTable &GetDamageTable(bool)const;
 bool CheckTripleAttack();
 int GetMeleeMinDamageMod_SE(int){return 0;}
 bool IsSpecialAttack(eSpecialAttacks){return false;}
 int TryAssassinate(int,int){return 0;}
 const Mob& GetInv()const{return *this;}
 bool GetItem(int)const{return true;}
 int GetSkillDmgAmt(int){return 0;}
 int frenzyBase(){
  int base=1;
  switch(74){
""" + frenzy + """
  }
  return -1;
 }
 int increment(bool unarmed){
  struct {int damage_done=0;} hit;
""" + bonus + """
  return hit.damage_done;
 }
 int minimum(int s,int backstab_percent=100){
  struct {int skill,base_damage,damage_done;} hit{s,0,1};
  int defender=0;
""" + floor + """
  return extra_mincap;
 }
};
using Client=Mob;
""" + function(source,'bool Mob::HasCombatClass(') + function(source,'uint8 Mob::GetHandToHandClass(') + helper + table + function(source,'bool Client::CheckTripleAttack(') + r"""
int main(){
 int floors=0,tables=0;
 for(int l=50;l<=60;l++){
  Mob m;m.level=l;
  assert(!m.increment(false));
  assert(m.frenzyBase()==(l==60?27:l>=55?26:l>50?25:23));
  assert(m.GetDamageTable(false).max_extra==210);
  for(int cls:{1,3,4,5,7,8,9,16}){
   Mob native=m;native.cls=cls;
   for(int slot=0;slot<3;slot++){
    Mob held=m;
    (slot==0?held.cls:slot==1?held.second:held.third)=cls;
    assert(held.increment(false)==(l>=55));
    assert(held.GetDamageTable(false).max_extra==(cls==7?(l==60?290:l>=56?285:l>=51?245:220):(l==60?285:l>=56?265:l>=51?245:210)));
    if(held.minimum(74)!=(l>50&&cls==16?4*l/5:0))++floors;
    if(held.GetDamageTable(false).max_extra!=native.GetDamageTable(false).max_extra)++tables;
    assert(held.minimum(8)==(l==60?120:l>50?l*3/2:50));
    assert(held.minimum(8,140)==held.minimum(8)*140/100);
   }
  }
  m.second=15;assert(m.increment(true)==(l>=55));assert(!m.increment(false));
  m.client=false;m.second=16;assert(m.minimum(74)==0);
  m.cls=16;assert(m.minimum(74)==(l>50?4*l/5:0));
 }
 for(int v:{0,1,10,20,30,40,50,100,200,225}){
  Mob m;m.skill=v;int successes=0;
  for(int i=1;i<=100;i++){z.random.roll=i;successes+=m.CheckTripleAttack();}
  assert(successes==100*v/(v+800));
 }
 std::cout<<"Frenzy mismatches "<<floors<<" melee table mismatches "<<tables<<std::endl;
 return floors||tables;
}
""",'c++20')
