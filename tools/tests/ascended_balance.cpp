// Source fragments are injected by ascended_balance.py before compilation.
#include "zone/ascended_effects.h"
#include <algorithm>
#include <string>
#include <random>
/*ROGUE*/
using uint32 = uint32_t;
using int64 = int64_t;
namespace Chat { constexpr int Spells=3, Yellow=4; }
namespace EQ::skills { constexpr int Skill1HPiercing=36, Skill2HPiercing=77; }
namespace SpellEffect { constexpr int Blind=20, PoisonCounter=36, DiseaseCounter=35, MovementSpeed=3, Root=99; }
constexpr int EFFECT_COUNT=12;
struct Spell {
	const char *name="fixture";
	int buff_duration=0, effect_id[12]{}, formula[12]{}, base_value[12]{}, max_value[12]{};
} spells[45000];
struct Buff {
	int spellid=0, ticsremaining=3, casterid=1, casterlevel=60, hit_number=0, melee_rune=0;
	int caston_x=0, caston_y=0, caston_z=0;
	uint32 counters=0;
	bool UpdateClient=false;
};
bool IsValidSpell(int id) { return id>0; }
bool IsBardSong(int id) { return id==714 || id==1759 || id==743 || id==260; }
bool IsBeneficialSpell(int id) { return id==714 || id==1759 || id==278 || id==260 || Ascended::Find(id); }
bool IsDetrimentalSpell(int id) { return !IsBeneficialSpell(id); }
bool IsCharmSpell(int id) { return id==260; }
bool IsFearSpell(int id) { return id==981 || id==789; }
bool IsBuffSpell(int id) { return id==456; }
bool IsEffectInSpell(int id, int effect) {
	return (effect==20 && (id==856 || id==44001 || id==44002)) || (effect==99 && id==44002);
}
int CalculatePoisonCounters(int id) { return id==857 || id==44001 ? 9 : 0; }
int CalculateDiseaseCounters(int id) { return id==836 ? 9 : 0; }
bool IsBlankSpellEffect(int id, int j) {
	auto& s=spells[id];
	return !s.effect_id[j] || (s.effect_id[j]==10 && !s.base_value[j] && s.formula[j]==100);
}
int CalcSpellEffectValue_formula(int, int value, int, int, int) { return value; }
struct Entity { Entity* GetMob(int) { return nullptr; } } entity_list;
namespace KunarkSustain { int Equipped(void*,void*) { return 1; } }

struct Player {
	Buff buffs[10];
	int hp=100, packets=0;
	int GetID() { return 1; }
	int GetHP() { return hp; }
	int GetMaxTotalSlots() { return 10; }
	int GetMaxBuffSlots() { return 10; }
	int GetCasterLevel(int) { return 60; }
	bool IsClient() { return true; }
	bool TryDispel(int,int,int) { return false; }
	Player* CastToClient() { return this; }
	Buff* GetBuffs() { return buffs; }
	void CastOnCure(int) {}
	void CastOnCurer(int) {}
	void Message(int,const char*,...) {}
	void CalculateNewFearpoint() { assert(false); }
	void SendBuffDurationPacket(Buff&,int) { ++packets; }
	void BuffFadeBySlot(int slot) { buffs[slot]=Buff{}; }
	void Arm(int id) {
		buffs[0]=Buff{};
		buffs[0].spellid=id;
		buffs[0].hit_number=Ascended::Find(id)->hits;
		NightcapFixedAA::Start(buffs[0], NightcapFixedAA::Now(),false);
	}
	void Cure(int effect,int effect_value) {
		int spell_id=Ascended::Purify;
		auto* caster=this;
		switch(effect) {
			/*BLIND*/
			/*POISON*/
			/*DISEASE*/
		}
	}
	bool Extend(int spell_id=Ascended::Encore) {
		/*ENCORE*/
		return false;
	}
	void Cleanse(int spell_id=Ascended::Escape) {
		/*SNARE*/
	}
	bool Lands(int spell_id,int spell_effectiveness) {
		auto *spelltar=this;
		/*WARD*/
		return spell_effectiveness>0;
	}
	int Swing(int damage,int skill=36,bool IsFromSpell=false,bool weapon=true) {
		struct { int damage_done, skill; } my_hit{damage,skill};
		/*PIERCE*/
		return my_hit.damage_done;
	}
	void Tap(int spell_id,int gain,bool gem,bool triggered,bool iBuffTic=false) {
		Player *attacker=this;
		struct Origin { Player* caster; int spell; bool gem,triggered; } cast{this,spell_id,gem,triggered};
		const auto* origin=&cast;
		int64 before_tap=hp;
		hp+=gain;
		/*TAP*/
	}
};

int main() {
	using namespace Ascended;
	for (const auto& a : abilities) {
		Buff b; b.spellid=a.spell;
		if (!a.seconds) continue;
		NightcapFixedAA::Start(b,123456,false);
		auto saved=b;
		assert(NightcapFixedAA::Remaining(saved,123456+1000*a.seconds-1,false)==1);
		assert(!NightcapFixedAA::Remaining(saved,123456+1000*a.seconds,false));
	}
	assert(!Delivery::Take(Will));
	assert(Delivery::Send(Will,[]{return Delivery::Take(Will) && !Delivery::Take(Will);}));
	assert(!Delivery::Send(Encore,[]{return Delivery::Take(Purify);}));
	std::cout<<"plan,classes,spent,ranks,frontal_pct,triple_pct,chaotic,fear_pct,run_pct,instrument,touch_proc,"
		"full_stabs_off,full_stabs_on,pierce_off,pierce_on,shield_total,song_ticks_added,"
		"poison_left,disease_left,speed_off,speed_on,fears_off,fears_on\n";
	std::string plan,classes;
	int spent,ranks,mask,frontal,triple,chaotic,fear,run,instrument,proc;
	while (std::cin>>plan>>classes>>spent>>ranks>>mask>>frontal>>triple>>chaotic>>fear>>run>>instrument>>proc) {
		std::mt19937 rng(1223);
		int stabs[2]={}, pierce[2]={}, shield=0, ticks=0, speed[2]={}, fears[2]={};
		if(mask&256) {
			// Exhaust the frontal and triple percentile rolls, forcing double success as a stress case.
			for(int f=0;f<100;f++) for(int t=0;t<100;t++) for(int click=0;click<2;click++) {
				Mob c,target;c.behind=false;c.armed=click;c.level=60;
				c.aabonuses.FrontalBackstabChance=frontal;
				c.aabonuses.TripleBackstab=triple;c.aabonuses.FrontalBackstabMinDmg=chaotic;
				zone->random.frontal=f<frontal;zone->random.extra=t<triple;
				c.TryBackstab(&target,10);assert(!c.armed);
				stabs[click]+=c.stabs-c.minimum_stabs;
			}
			assert(stabs[1]-stabs[0]==100*(100-frontal));
			for(int window=0;window<100;window++) {
				Player off,on;on.Arm(Expose);
				assert(on.Swing(100,8)==100 && on.Swing(100,36,true)==100 && on.Swing(0)==0);
				int hits=0, bonus=0;
				const int start_bonus=pierce[1]-pierce[0];
				for(int n=0;n<60;n++) {
					int dmg=0;
					if (rng()%100<75) {
						const bool critical=rng()%5==0;
						dmg=(80+int(rng()%81))*(critical ? 2 : 1);
					}
					int a=off.Swing(dmg),b=on.Swing(dmg,n%2?36:77);
					if(dmg>0 && ++hits<=3) bonus+=dmg/5;
					pierce[0]+=a;pierce[1]+=b;
				}
				assert(!on.buffs[0].spellid && pierce[1]-pierce[0]-start_bonus==bonus);
			}
		}
		if(mask&16) {
			for(int missing : {0,1,50,250,535,708,2000}) {
				Player p;p.Arm(Covenant);
				if(proc) p.Tap(11623,175,false,true);
				p.Tap(456,80,true,false,true);
				assert(p.buffs[0].hit_number==1);
				const int heal=std::min(missing,708);
				p.Tap(1618,heal,true,false);
				p.Tap(1618,708,true,false);
				auto& pool=p.buffs[0].melee_rune;
				assert(pool==std::min(300,heal/2));
				int first=75,second=900;
				Absorb(first,pool);Absorb(second,pool);
				assert(!pool && first+second==975-std::min(300,heal/2));shield+=975-first-second;
			}
		}
		if(mask&128) {
			Player p;assert(!p.Extend());
			int ids[]={714,1759,714,743,260,278,714};
			for(int i=0;i<7;++i) p.buffs[i].spellid=ids[i];
			p.buffs[2].casterid=2;p.buffs[6].ticsremaining=-1;
			assert(p.Extend() && p.packets==2);
			for(int i=0;i<7;++i) assert(p.buffs[i].ticsremaining==(i==6?-1:i<2?5:3));
			ticks=p.buffs[0].ticsremaining+p.buffs[1].ticsremaining-6;
		}
		Player p;
		p.buffs[1].spellid=857;p.buffs[2].spellid=836;p.buffs[3].spellid=856;p.buffs[4].spellid=838;
		p.buffs[1].counters=p.buffs[2].counters=9;
		p.Cure(20,1);p.Cure(36,-4);p.Cure(35,-4);
		assert(!p.buffs[3].spellid && p.buffs[4].spellid==838 && p.buffs[1].counters==5 && p.buffs[2].counters==5);
		Player small;small.buffs[1].spellid=small.buffs[2].spellid=857;
		small.buffs[1].counters=2;small.buffs[2].counters=4;small.Cure(36,-4);
		assert(!small.buffs[1].spellid && small.buffs[2].counters==2);
		Player mixed;
		mixed.buffs[1].spellid=44001;mixed.buffs[1].counters=9;mixed.buffs[2].spellid=44002;
		mixed.Cure(20,1);mixed.Cure(36,-4);
		assert(mixed.buffs[1].spellid==44001 && mixed.buffs[1].counters==5 && mixed.buffs[2].spellid==44002);
		if(mask&8) {
			Player m;
			m.buffs[1].spellid=242;m.buffs[2].spellid=133;m.buffs[3].spellid=838;m.buffs[4].spellid=278;
			spells[242].effect_id[0]=10;spells[242].formula[0]=100;
			spells[242].effect_id[1]=3;spells[242].base_value[1]=-40;
			spells[133].effect_id[1]=99;spells[838].effect_id[0]=79;
			spells[838].effect_id[1]=3;spells[838].base_value[1]=-65;
			m.Cleanse();
			assert(!m.buffs[1].spellid && m.buffs[2].spellid && m.buffs[3].spellid && m.buffs[4].spellid);
			speed[0]=run;speed[1]=std::max(run,Speed(0));
			assert(Speed(80)==80 && Speed(40)==60 && Speed(-65)==-65);
		}
		// 100 phase offsets. One ward at t=0 and nine 36-second roars per five minutes.
		for(int seed=0;seed<100;seed++) for(int click=0;click<2;click++) {
			Player w;if(click) w.Arm(Will);
			assert(!w.Lands(789,0) && w.Lands(838,100));
			if(click) assert(w.buffs[0].hit_number==1);
			for(int n=0;n<9;n++) {
				if(n==1) w.BuffFadeBySlot(0);
				bool natural=(seed+37*n)%100<fear;
				bool land=w.Lands(981,natural?0:100);
				fears[click]+=land;
				if(n==0 && !natural && click) assert(!land && w.Lands(789,100));
			}
		}
		assert(fears[0]-fears[1]==100-fear);
		std::cout<<plan<<','<<classes<<','<<spent<<','<<ranks<<','<<frontal<<','<<triple<<','<<chaotic<<','<<fear<<','<<run<<','<<instrument<<','<<proc
			<<','<<stabs[0]<<','<<stabs[1]<<','<<pierce[0]<<','<<pierce[1]<<','<<shield<<','<<ticks
			<<','<<p.buffs[1].counters<<','<<p.buffs[2].counters<<','<<speed[0]<<','<<speed[1]<<','<<fears[0]<<','<<fears[1]<<'\n';
	}
}
