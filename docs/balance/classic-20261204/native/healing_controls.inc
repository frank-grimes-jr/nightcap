// Native controls only: no production spell/item/AA definitions are changed.
#include "zone/nightcap_sympathetic.h"
#include "zone/zone_hunt.h"

class HealingControlSubject:public Subject {
    std::vector<std::unique_ptr<EQ::ItemData>> synthetic;
public:
    void arm(int spell) {
        casting_spell_id=spell;casting_spell_aa_id=0;delaytimer=false;attacked_count=0;
        GetPTimers().Disable(pTimerSpellStart+spell);GetPP().mem_spells[0]=spell;
        GetPP().skills[EQ::skills::SkillChanneling]=200;SaveSpellLoc();SetMana(GetMaxMana());
    }
    void noncritical(){aabonuses.CriticalHealChance=0;spellbonuses.CriticalHealChance=0;itembonuses.CriticalHealChance=0;}
    void synthetic_cap_stress(){
        const auto*old=GetInv().GetItem(17);check(old,"cap control requires equipped chest");
        auto data=std::make_unique<EQ::ItemData>(*old->GetItem());data->HealAmt=5000;data->SpellDmg=5000;
        EQ::ItemInstance replacement(data.get(),1);
        for(int n=EQ::invaug::SOCKET_BEGIN;n<=EQ::invaug::SOCKET_END;++n)if(auto*aug=old->GetAugment(n))replacement.PutAugment(n,*aug);
        GetInv().PutItem(17,replacement);synthetic.push_back(std::move(data));CalcBonuses();
    }
};

void RunHealingControls(const json &input,json &out){
    for(const auto &c:input.value("healing_controls",json::array()))for(bool after:{false,true}){
        auto*p=new HealingControlSubject();p->init(c);for(auto&r:c["slots"])p->equip(r,input["policy"],after,true);
        auto aa=p->purchase(c);p->CalcBonuses();entity_list.AddClient(p);p->SetTarget(p);p->SetMana(p->GetMaxMana());
        json row={{"id",c["id"]},{"stage",after?"after":"before"},{"attributes",p->attributes()},{"aa",aa}};
        for(int spell:{200,17,12,15}){
            check(p->GetSpellMinLevel(spell)<=p->GetLevel(),"control spell not legal");
            p->noncritical();seed=42;zone->random.Reseed();EQ::Random::Instance()->Reseed();
            const auto base=p->CalcSpellEffectValue(spell,0,p->GetLevel(),10,p);
            const int64 direct=NightcapHeroicCast::Cast::Deliver(true,[&]{return p->GetActSpellHealing(spell,base,p);});
            check(p->GetMaxHP()>direct+49,"control recipient lacks non-overheal capacity");
            NightcapSympathetic::Cast receipt;receipt.effect=NightcapSympathetic::Effect::Healing;
            receipt.recipient=p;receipt.recipient_id=p->GetID();receipt.Record(NightcapSympathetic::Line::Healing,direct);
            receipt.Record(NightcapSympathetic::Line::Healing,direct); // largest-slot contract, not summed
            p->SetHP(1);p->ApplySympatheticClick(receipt);const auto sympathetic=p->GetHP()-1;
            check(sympathetic==std::min<int64>(48,direct/20),"sympathetic 5 percent/48 limit");
            p->SetHP(p->GetMaxHP()-2);p->ApplySympatheticClick(receipt);const auto overheal=p->GetHP()-(p->GetMaxHP()-2);
            check(overheal==std::min<int64>(2,sympathetic),"sympathetic overheal");
            receipt.worn_heal=true;p->SetHP(1);p->ApplySympatheticClick(receipt);check(p->GetHP()==1,"worn heal must take precedence");
            json casts=json::array();
            for(bool enabled:{false,true}){
                if(enabled)check(p->SpellFinished(44380,p),"sympathetic buff application");else p->BuffFadeBySpellID(44380);
                p->noncritical();p->SetHP(1);p->arm(spell);seed=42;zone->random.Reseed();EQ::Random::Instance()->Reseed();
                p->CastedSpellFinished(spell,p->GetID(),EQ::spells::CastingSlot::Gem1,spells[spell].mana);
                casts.push_back(p->GetHP()-1);
            }
            check(casts[1].get<int64>()-casts[0].get<int64>()==sympathetic,"one sympathetic addition per completed cast");
            row["spells"].push_back({{"spell",spell},{"direct",direct},{"sympathetic",sympathetic},{"overheal",overheal},{"casts_off_on",casts}});
            p->BuffFadeBySpellID(44380);
        }
        for(int spell:{13502,13503,13504,16139,16140,16141}){
            p->noncritical();p->SetHP(1);seed=42;zone->random.Reseed();EQ::Random::Instance()->Reseed();
            check(p->SpellFinished(spell,p,EQ::spells::CastingSlot::Item,0,0xFFFFFFFF,0,true),"Paladin proc application");
            row["paladin_procs"].push_back({{"spell",spell},{"healed",p->GetHP()-1}});
        }
        p->synthetic_cap_stress();
        const int heal_cap=RuleI(Character,ItemHealAmtCap)+NightcapHunt::OutputHeadroom(*p,true);
        const int spell_cap=RuleI(Character,ItemSpellDmgCap)+NightcapHunt::OutputHeadroom(*p,false);
        check(p->GetHealAmt()==heal_cap&&p->GetSpellDmg()==spell_cap,"native output caps/headroom");
        row["synthetic_cap_control"]={{"heal",p->GetHealAmt()},{"spell_damage",p->GetSpellDmg()},
            {"base_heal_cap",RuleI(Character,ItemHealAmtCap)},{"base_spell_cap",RuleI(Character,ItemSpellDmgCap)},
            {"heal_headroom",heal_cap-RuleI(Character,ItemHealAmtCap)},{"spell_headroom",spell_cap-RuleI(Character,ItemSpellDmgCap)}};
        out["healing_controls"].push_back(row);p->SetTarget(nullptr);p->SetPosition(300000+out["healing_controls"].size()*1000,300000,0);
    }
}
