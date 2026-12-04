// Included only by the isolated current-source diagnostic, after Subject/Threat.
// This is a fixed-position offensive controller, not a complete raid encounter.
#include "common/combat_ability_timer.h"
#include <map>

class ClassicMeleeSubject : public Subject {
public:
	using Mob::TryCombatProcs;
	uint32 ranged_interval() { return ranged_timer.GetSetAtTrigger(); }
};

class ClassicMeleeTarget : public Threat {
public:
	using Threat::Threat;
	std::string action = "none";
	json channels = json::object();
	uint64 total = 0;
	uint64 events = 0;
	std::vector<uint64> nested_losses;
	void training_health() { base_hp = max_hp = current_hp = 1000000000; dead = false; }
	void Damage(Mob *from, int64 amount, uint16 spell, EQ::skills::SkillType skill,
		bool avoidable=true, int8 slot=-1, bool tick=false,
		eSpecialAttacks special=eSpecialAttacks::None) override
	{
		const auto before = GetHP();
		nested_losses.push_back(0);
		NPC::Damage(from,amount,spell,skill,avoidable,slot,tick,special);
		const uint64 inclusive = std::max<int64>(0,before-GetHP());
		const uint64 loss = inclusive >= nested_losses.back() ? inclusive-nested_losses.back() : 0;
		nested_losses.pop_back();
		if(!nested_losses.empty())nested_losses.back()+=inclusive;
		const auto kind = spell != SPELL_UNKNOWN ? (tick ? "periodic_spell" : "triggered_spell") :
			(skill == EQ::skills::SkillArchery ? "bow" :
			 (action == "primary" || action == "secondary" ? "weapon" : "combat_skill"));
		const auto key = std::string(kind)+":"+action+":"+std::to_string(skill)+":"+std::to_string(spell);
		if (!channels.contains(key)) channels[key] = {{"kind",kind},{"action",action},
			{"skill",skill},{"spell",spell},{"calls",0},{"landed",0},{"damage",0},{"requested_positive",0}};
		auto &row = channels[key];
		row["calls"] = row["calls"].get<uint64>()+1;
		row["landed"] = row["landed"].get<uint64>()+(loss>0);
		row["damage"] = row["damage"].get<uint64>()+loss;
		row["requested_positive"] = row["requested_positive"].get<uint64>()+std::max<int64>(0,amount);
		total += loss; ++events;
	}
};

void RunClassicMelee(const json &input, json &out)
{
	out["melee_scope"] = "Fixed-position native offense controller. Current NPC defenses; HP raised only in memory to prevent truncation, no incoming NPC AI. Native attack rounds/double attack/flurry/dual wield/proc rolls and combat-ability handler/cooldowns. Bow samples resolve native contacts without projectile flight/ammo consumption. Six-second native buff ticks. No encounter win-rate or player acceptance claim.";
	for (const auto &c : input.value("melee_cases",json::array())) for (bool after : {false,true}) {
		seed=c.value("seed",42);zone->random.Reseed();EQ::Random::Instance()->Reseed();
		auto *p = new ClassicMeleeSubject();p->init(c);
		for (const auto &r : c["slots"]) p->equip(r,input["policy"],after,c.value("exact_sockets",true));
		auto aa=p->purchase(c);p->CalcBonuses();entity_list.AddClient(p);
		const auto *type=content_db.LoadNPCTypesData(c.value("npc_id",32002));check(type,"melee target missing");
		auto *t=new ClassicMeleeTarget(type,nullptr,glm::vec4(0,5,0,256),GravityBehavior::Water);
		entity_list.AddNPC(t,false);p->SetTarget(t);
		const auto real_target_hp=t->GetMaxHP();t->training_health();
		p->SetHP(p->GetMaxHP());p->SetMana(p->GetMaxMana());p->SetAttackTimer();
		if (c.value("behind",false)) {
			if (!p->BehindMob(t,p->GetX(),p->GetY())) t->SetHeading(0);
			check(p->BehindMob(t,p->GetX(),p->GetY()),"backstab position invalid");
		}
		const bool bow=c.value("bow",false);
		const bool weapons=c.value("weapons",true)&&!bow;
		if (bow) t->SetPosition(0,50,0);
		check(p->IsAttackAllowed(t),"melee target not attackable");
		if (!bow) check(p->CombatRange(t),"melee target outside range");
		const auto primary=p->GetAttackTimer().GetSetAtTrigger();
		const auto secondary=p->GetAttackDWTimer().GetSetAtTrigger();
		const auto ranged=p->ranged_interval();
		const bool dual=weapons&&p->CanThisClassDualWield()&&p->GetAttackDWTimer().Enabled();
		check(primary>0&&(!dual||secondary>0)&&(!bow||ranged>0),"invalid melee timer");
		json requests=json::object();
		std::map<int,uint32> next_skill;
		const auto skills=c.value("skills",std::vector<int>{});
		for (auto skill : skills) {
			check(skill>=0&&skill<=EQ::skills::HIGHEST_SKILL&&p->GetSkill(static_cast<EQ::skills::SkillType>(skill))>0,"unavailable requested skill "+std::to_string(skill)+" in "+c["id"].get<std::string>());
			requests[std::to_string(skill)]={{"attempts",0},{"timer_started",0},{"native_damage_calls",0}};
		}
		uint32 next_primary=primary,next_secondary=secondary,next_ranged=ranged;
		uint32 primary_rounds=0,secondary_opportunities=0,secondary_rounds=0,bow_contacts=0;
		const uint32 duration=c.value("duration_ms",120000);
		check(duration>0&&duration<=600000,"invalid melee duration");
		// Seed again after deterministic construction and stat sampling.
		seed=c.value("seed",42);zone->random.Reseed();EQ::Random::Instance()->Reseed();
		for (uint32 ms=0;ms<=duration;ms+=10) {
			if (weapons&&ms>=next_primary) {
				t->action="primary";
				p->TryCombatProcs(p->GetInv().GetItem(EQ::invslot::slotPrimary),t,EQ::invslot::slotPrimary);
				p->DoAttackRounds(t,EQ::invslot::slotPrimary);
				if (p->TryDoubleMeleeRoundEffect()) p->DoAttackRounds(t,EQ::invslot::slotPrimary);
				++primary_rounds;next_primary+=primary;
			}
			if (dual&&ms>=next_secondary) {
				++secondary_opportunities;next_secondary+=secondary;
				if(p->CheckDualWield()) {
					t->action="secondary";
					p->TryCombatProcs(p->GetInv().GetItem(EQ::invslot::slotSecondary),t,EQ::invslot::slotSecondary);
					p->DoAttackRounds(t,EQ::invslot::slotSecondary);++secondary_rounds;
				}
			}
			if (bow&&ms>=next_ranged) {
				auto *weapon=p->GetInv().GetItem(EQ::invslot::slotRange);
				auto *ammo=p->GetInv().GetItem(EQ::invslot::slotAmmo);
				check(weapon&&ammo&&weapon->GetItem()->ItemType==EQ::item::ItemTypeBow&&ammo->GetItem()->ItemType==EQ::item::ItemTypeArrow,"invalid bow/ammo fixture");
				t->action="archery";
				const auto contact=[&] {
					// Preserve the actual normal-arrow provenance and native cached
					// launch damage when bypassing flight in this contact-only probe.
					const int launch_damage=p->GetWeaponDamage(t,weapon)+p->GetWeaponDamage(t,ammo);
					p->DoArcheryAttackDmg(t,weapon,ammo,launch_damage,0,0,0,weapon->GetID(),ammo->GetID(),nullptr,EQ::invslot::slotAmmo);
					++bow_contacts;
				};
				contact();if(p->CheckDoubleRangedAttack())contact();
				next_ranged+=ranged;
			}
			for (auto skill : skills) {
				if (ms<next_skill[skill]) continue;
				const auto timer=EQ::skills::CombatAbilityTimer(static_cast<EQ::skills::SkillType>(skill),p->IsMulticlassMember(Class::Monk),true);
				auto *before=p->GetPTimers().Get(timer);
				if(before&&before->GetRemainingTime()) continue;
				t->action="skill_"+std::to_string(skill);
				const auto calls=t->events;
				CombatAbility_Struct action{};action.m_target=t->GetID();action.m_atk=100;action.m_skill=skill;
				p->OPCombatAbility(&action);
				auto &r=requests[std::to_string(skill)];
				r["attempts"]=r["attempts"].get<int>()+1;
				auto *after_timer=p->GetPTimers().Get(timer);
				r["timer_started"]=r["timer_started"].get<int>()+(after_timer&&after_timer->GetRemainingTime()>0);
				r["native_damage_calls"]=r["native_damage_calls"].get<uint64>()+t->events-calls;
				next_skill[skill]=ms+250;
				break; // One requested combat button per 10ms controller step.
			}
			if(ms>0&&ms%6000==0) {t->action="buff_tick";t->BuffProcess();p->BuffProcess();}
			p->pulse();
			check(!t->dead&&t->GetHP()>0,"training target exhausted in "+c["id"].get<std::string>()+" at "+std::to_string(ms)+" hp "+std::to_string(t->GetHP())+" max "+std::to_string(t->GetMaxHP()));
			// No defensive DPS/survival claim: reset the attacker's HP after ripostes.
			p->dead=false;p->SetHP(p->GetMaxHP());
			if(ms<duration) advance(10);
		}
		check(t->total>0,"melee controller produced no landed damage");
		uint64 channel_sum=0;for(const auto &r:t->channels)channel_sum+=r["damage"].get<uint64>();
		check(channel_sum==t->total,"damage ledger mismatch");
		out["melee_cases"].push_back({{"id",c["id"]},{"stage",after?"after":"before"},{"seed",seed},
			{"duration_ms",duration},{"damage",t->total},{"channels",t->channels},{"skill_requests",requests},
			{"aa",aa},{"spent_points",p->GetPP().aapoints_spent},{"stats",p->offense_stats()},
			{"heroic_str",p->GetHeroicSTR()},{"heroic_dex",p->GetHeroicDEX()},{"spell_damage",p->GetSpellDmg()},
			{"target_id",c.value("npc_id",32002)},{"target_original_hp",real_target_hp},
			{"primary_rounds",primary_rounds},{"secondary_opportunities",secondary_opportunities},
			{"secondary_rounds",secondary_rounds},{"bow_contacts",bow_contacts},
			{"primary_interval_ms",primary},{"secondary_interval_ms",secondary},{"ranged_interval_ms",ranged}});
		t->SetTarget(nullptr);t->WipeHateList();p->SetTarget(nullptr);
		const auto offset=300000+out["melee_cases"].size()*1000;
		t->SetPosition(offset,offset,0);p->SetPosition(offset,offset,0);
	}
}
