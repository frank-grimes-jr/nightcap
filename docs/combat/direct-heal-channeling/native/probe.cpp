#include "zone/nightcap_heroic_cast.h"
#include "zone/nightcap_sympathetic.h"
#include "zone/client.h"
#include "zone/zone.h"
#include "zone/entity.h"
#include "common/json/json.hpp"
#include "common/ptimer.h"
#include <filesystem>
#include <fstream>
using json=nlohmann::json;
extern Zone *zone;
extern "C" unsigned int __wrap__ZNSt13random_device9_M_getvalEv(void*){return 20261206u;}
static void check(bool ok,const std::string& why){if(!ok)throw std::runtime_error(why);}
bool NightcapBalancePreflight(int argc,char **argv){
 if(argc!=3||std::string(argv[1])!="tests:balance"||(std::filesystem::current_path()!="/tmp/nightcap-direct-heal-channeling-20261206-v2/local/fixture"&&std::filesystem::current_path()!="/tmp/nightcap-direct-heal-channeling-20261206-v2/production/fixture"))return false;
 std::ifstream f("eqemu_config.json");json c;f>>c;auto&s=c["server"];
 return s["database"]["db"]=="peq"&&s["database"]["username"]=="balance_rounding"&&s["database"]["host"]=="nightcap-current-aa-db-20261205"&&s["auto_database_updates"]=="false"&&!s.contains("content_database");
}
class Subject:public Client{
public:
 int forced_ha=0;
 int32 GetHealAmt()const override{return forced_ha;}
 void init(int cls){class_=cls;level=50;race=base_race=1;auto&p=GetPP();p.class_=cls;p.level=50;p.race=1;
 p.STR=p.STA=p.AGI=p.DEX=p.INT=p.WIS=p.CHA=100;p.hunger_level=p.thirst_level=6000;
 SetClientVersion(EQ::versions::ClientVersion::RoF2);GetInv().SetInventoryVersion(EQ::versions::ClientVersion::RoF2);
 for(int k=0;k<=EQ::skills::HIGHEST_SKILL;k++)p.skills[k]=200;
 CalcBonuses();capacity();SetPosition(0,0,0);SaveSpellLoc();}
 void capacity(){max_hp=30000;max_mana=10000;SetHP(20000);SetMana(10000);}
 void arm(int spell,int delivery=0){UnStun();SetPosition(0,0,0);capacity();casting_spell_id=spell;casting_spell_aa_id=delivery==2?1:0;
 casting_spell_slot=delivery==1?EQ::spells::CastingSlot::Item:EQ::spells::CastingSlot::Gem1;
 casting_spell_inventory_slot=delivery==1?17:0xFFFFFFFF;delaytimer=false;attacked_count=0;
 GetPTimers().Disable(pTimerSpellStart+spell);GetPP().mem_spells[0]=delivery==3?0:spell;SaveSpellLoc();}
 void hit(Subject* attacker,EQ::skills::SkillType skill=EQ::skills::SkillHandtoHand,uint16 incoming=SPELL_UNKNOWN){int64 d=1;bool avoid=false;CommonDamage(attacker,d,incoming,skill,avoid,-1,false);}
 int count(){return attacked_count;}
 void resist_stun(){spellbonuses.StunResist=1000;spellbonuses.FrontalStunResist=1000;}
 void definite_stun(){spellbonuses.PersistantCasting=-1;itembonuses.PersistantCasting=0;aabonuses.PersistantCasting=0;Stun(1000);}
};
int NightcapBalanceMain(int argc,char**argv){
 EQEmuLogSys::Instance()->SilenceConsoleLogging();
 check(RuleManager::Instance()->SetRule("Spells:NightcapTHJBehaviors","true"),"rule");
 zone=new Zone(32,0,"soldungb");zone->LoadBaseData();zone->LoadAlternateAdvancement();
 auto target=new Subject();target->init(3);entity_list.AddClient(target);
 auto attacker=new Subject();attacker->init(1);entity_list.AddClient(attacker);
 auto seed=zone->random;auto reset=[&](int n){zone->random=seed;for(int k=0;k<n;k++)zone->random.Real(0,100);};
 json out;out["scope"]="Native CommonDamage plus timed-cast completion, forced HA/max HP/mana, no equipped items; target-specific current spell and item caches. Not a raid encounter or client QA.";
 for(int cls:{2,3,4,6,10,15}){
  fprintf(stderr,"class %d\n",cls);
  auto c=new Subject();c->init(cls);entity_list.AddClient(c);
  std::vector<int> ids{200,17,12};if(cls==3||cls==4||cls==15)ids.push_back(5011);if(cls==2||cls==3||cls==6||cls==10)ids.push_back(15);
  for(int spell:ids){
   auto&row=out["heals"][std::to_string(cls)+":"+std::to_string(spell)];
   row["delivery_metadata"]={{"caster_level",c->GetCasterLevel(spell)},{"is_bard_song",IsBardSong(spell)},{"is_buff",IsBuffSpell(spell)},{"target_type",spells[spell].target_type}};
   for(int ha:{0,100,250,750}){c->forced_ha=ha;auto base=c->CalcSpellEffectValue(spell,0,50,10,c);
    auto value=NightcapHeroicCast::Cast::Deliver(true,[&]{return c->GetActSpellHealing(spell,base,target);});
    auto&r=row["strength"][std::to_string(ha)];r={{"base",base},{"direct",value},{"cast_ms",c->GetActSpellCasttime(spell,spells[spell].cast_time)},{"mana",spells[spell].mana}};
    NightcapSympathetic::Cast receipt;receipt.effect=NightcapSympathetic::Effect::Healing;receipt.recipient=target;receipt.recipient_id=target->GetID();receipt.Record(NightcapSympathetic::Line::Healing,value);
    target->SetHP(1000);c->ApplySympatheticClick(receipt);r["sympathetic_full"]=target->GetHP()-1000;
    target->SetHP(target->GetMaxHP()-2);c->ApplySympatheticClick(receipt);r["sympathetic_overheal"]=target->GetHP()-(target->GetMaxHP()-2);
    receipt.worn_heal=true;target->SetHP(1000);c->ApplySympatheticClick(receipt);r["worn_precedence"]=target->GetHP()-1000;
   }
   c->forced_ha=250;
   for(bool symp:{false,true}){
    if(symp){check(c->SpellFinished(44380,c),"sympathetic buff");check(c->FindBuff(44380),"buff applied");}else c->BuffFadeBySpellID(44380);
    for(int mode=0;mode<5;mode++){
     const int hits=mode==1?4:(mode==2||mode==4?8:0);int landed=0,counts=0;int64 healing=0;
     for(int n=0;n<100;n++){
      reset(n);c->arm(spell);c->SetTarget(target);target->SetHP(1000);
      for(int h=0;h<hits;h++)c->hit(attacker);counts+=c->count();
      if(mode>=3)c->SetPosition(0.2f,0,0);
      c->CastedSpellFinished(spell,target->GetID(),EQ::spells::CastingSlot::Gem1,spells[spell].mana);
      auto gain=target->GetHP()-1000;landed+=gain>0;healing+=gain;
     }
     row["pressure"].push_back({{"sympathetic",symp},{"mode",mode},{"hits",hits},{"attempts",100},{"landed",landed},{"healing",healing},{"attacked_count_sum",counts}});
    }
   }
   c->BuffFadeBySpellID(44380);
  }
 }
 fprintf(stderr,"controls\n");auto c=new Subject();c->init(3);entity_list.AddClient(c);
 std::ofstream partial(std::string(argv[2])+".partial");partial<<out.dump(1);partial.close();for(int delivery=0;delivery<4;delivery++){c->arm(15,delivery);c->hit(attacker);out["delivery_counter"][std::to_string(delivery)]=c->count();}
 RuleManager::Instance()->SetRule("Spells:NightcapTHJBehaviors","false");c->arm(15);c->hit(attacker);out["rule_off_counter"]=c->count();RuleManager::Instance()->SetRule("Spells:NightcapTHJBehaviors","true");
 for(int skill:{int(EQ::skills::SkillArchery),int(EQ::skills::SkillThrowing),int(EQ::skills::SkillKick),int(EQ::skills::SkillBackstab)}){c->arm(15);c->hit(attacker,static_cast<EQ::skills::SkillType>(skill));out["skill_counter"][std::to_string(skill)]=c->count();}
 out["environment_control"]="extracted guard test only: synthetic null attacker + handtohand crashes unchanged baseline packet path";fprintf(stderr,"self\n");c->arm(15);c->hit(c);out["self_damage_counter"]=c->count();c->arm(15);c->hit(attacker,EQ::skills::SkillHandtoHand,0);out["invalid_zero_counter"]=c->count();
 fprintf(stderr,"stun\n");c->arm(15);c->definite_stun();out["actual_stun_interrupts"]=!c->IsCasting();c->UnStun();
 fprintf(stderr,"bash\n");c->resist_stun();int active=0;for(int n=0;n<300;n++){reset(n);c->arm(15);c->hit(attacker,EQ::skills::SkillBash);active+=c->IsCasting();}out["bash_with_stun_resist"]={{"attempts",300},{"casting_survived",active}};
 // Counter-only controls do not claim that pet/group targets or future spells were cast legally.
 fprintf(stderr,"spellcontrols\n");for(int id:{3,14,1413,393,202,44380,13502,16139})if(IsValidSpell(id)){c->arm(id);c->hit(attacker);out["spell_counter"][std::to_string(id)]={{"name",spells[id].name},{"attacked_count",c->count()}};}
 std::ofstream f(argv[2]);f<<out.dump(1);return 0;
}
