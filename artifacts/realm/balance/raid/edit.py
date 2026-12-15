from setup import *
base=Path('server-mods/code')
o=a/'raid'
paths=['common/kunark_sustain.h','zone/client_mods.cpp','zone/attack.cpp','zone/spell_effects.cpp','zone/spells.cpp']
for file in paths:
 p=base/file
 data=p.read_bytes()
 assert run(b,'cat',w+'/source/'+file).replace(b'\r',b'')==data.replace(b'\r',b''),file
 (o/p.name).write_bytes(data)
def edit(file,src,new):
 p=base/file
 s=p.read_bytes()
 nl=b'\r\n' if b'\r\n' in s else b'\n'
 old=src.encode().replace(b'\n',nl)
 assert s.count(old)==1,src
 p.write_bytes(s.replace(old,new.encode().replace(b'\n',nl)))
edit(paths[0],'class Client;', 'class Client;\nclass Mob;')
edit(paths[0],'int Equipped(Client *c);','''// General and frontal stun saves roll independently. Cap the probability
// of either succeeding, without increasing a weaker second save.
inline void LimitStun(int &frontal, int &general)
{
	frontal = std::min(frontal, 85);
	const int first = std::max(0, frontal);
	general = std::min(general, (85 - first) * 100 / (100 - first));
}

inline int RemedyCost(int mana, float hp)
{
	return hp < 35 && mana > 0 ? mana - mana / 5 : mana;
}

inline int EvasiveAccuracy(int accuracy)
{
	return accuracy > 0 ? static_cast<int>(static_cast<int64_t>(accuracy) * 122 / 100) : accuracy;
}

inline constexpr int DefensiveOffset = 30;
bool Encounter(Client *c, Mob *opponent);
int Equipped(Client *c);''')
edit(paths[1],'int KunarkSustain::Equipped(Client *c)','bool KunarkSustain::Encounter(Client *c, Mob *opponent)')
edit(paths[1],'''	const auto area = zone->GetZoneID();
	if (area < 86 || area > 108 || NightcapProgression::EffectiveEra(c) != 1) { return 0; }
	for (const auto &entry : entity_list.GetNPCList()) {
		auto *npc = entry.second;
		if (!npc || !Raid(area, npc->GetNPCTypeID()) || !npc->CheckAggro(c)) { continue; }
		int pieces = 0;
		for (int slot = EQ::invslot::slotCharm; slot <= EQ::invslot::slotWaist; ++slot) {
			auto *item = c->GetInv().GetItem(slot);
			if (item && EligibleItem(item->GetID()) && ++pieces == 5) { break; }
		}
		return pieces;
	}
	return 0;''','''	const auto area = zone->GetZoneID();
	if (area < 86 || area > 108 || NightcapProgression::EffectiveEra(c) != 1) { return false; }
	auto engaged = [area, c](Mob *npc) {
		return npc && npc->IsNPC() && Raid(area, npc->GetNPCTypeID()) && npc->CheckAggro(c);
	};
	if (opponent) { return engaged(opponent); }
	for (const auto &entry : entity_list.GetNPCList()) {
		if (engaged(entry.second)) { return true; }
	}
	return false;
}

int KunarkSustain::Equipped(Client *c)
{
	if (!Encounter(c, nullptr)) { return 0; }
	int pieces = 0;
	for (int slot = EQ::invslot::slotCharm; slot <= EQ::invslot::slotWaist; ++slot) {
		auto *item = c->GetInv().GetItem(slot);
		if (item && EligibleItem(item->GetID()) && ++pieces == 5) { break; }
	}
	return pieces;''')
for file in paths[2:4]:edit(file,'#include "common/spdat.h"','#include "common/spdat.h"\n#include "common/kunark_sustain.h"')
edit(paths[2],'''	auto accuracy = hit.tohit;
	if (accuracy == -1)
		return true;''','''	auto accuracy = hit.tohit;
	if (accuracy == -1)
		return true;

	// Recover part of Evasive's accuracy penalty against the raid opponent only.
	if (attacker->IsClient() && hit.skill != EQ::skills::SkillArchery &&
		hit.skill != EQ::skills::SkillThrowing && attacker->FindBuff(4503) &&
		KunarkSustain::Encounter(attacker->CastToClient(), defender)) {
		accuracy = KunarkSustain::EvasiveAccuracy(accuracy);
	}''')
edit(paths[2],'	damage_bonus_mod += GetMeleeDamageMod_SE(skill);','''	damage_bonus_mod += GetMeleeDamageMod_SE(skill);
	if (IsClient() && defender && skill != EQ::skills::SkillArchery &&
		skill != EQ::skills::SkillThrowing && FindBuff(4499) &&
		KunarkSustain::Encounter(CastToClient(), defender)) {
		damage_bonus_mod += KunarkSustain::DefensiveOffset;
	}''')
edit(paths[2],'					if (zone->random.Roll(stun_resist2)) {','''					if (KunarkSustain::Encounter(other->CastToClient(), this)) {
						KunarkSustain::LimitStun(stun_resist2, stun_resist);
					}
					if (zone->random.Roll(stun_resist2)) {''')
edit(paths[2],'''				if (zone->random.Int(1, 100) > stun_resist2) {
					// stun resist 2 failed
					// time to check SpellEffect::StunResist and mod2 stun resist
					int stun_resist =
						spellbonuses.StunResist + itembonuses.StunResist + aabonuses.StunResist;''','''				int stun_resist = spellbonuses.StunResist + itembonuses.StunResist + aabonuses.StunResist;
				if (IsClient() && attacker && KunarkSustain::Encounter(CastToClient(), attacker)) {
					KunarkSustain::LimitStun(stun_resist2, stun_resist);
				}
				if (zone->random.Int(1, 100) > stun_resist2) {''')
edit(paths[3],'						stun_resist += aabonuses.StunResist;','''						stun_resist += aabonuses.StunResist;
						if (IsClient() && caster && KunarkSustain::Encounter(CastToClient(), caster)) {
							stun_resist = std::min(stun_resist, 85);
						}''')
edit(paths[4],'''		mana_cost = spell.mana;''','''		mana_cost = spell.mana;
		// Snapshot emergency eligibility at the gem request, before ordinary focus.
		if (spell_id == 1518 && IsClient() && slot < CastingSlot::MaxGems &&
			target_id == GetID() && GetHPRatio() < 35 &&
			KunarkSustain::Encounter(CastToClient(), nullptr)) {
			mana_cost = KunarkSustain::RemedyCost(mana_cost, GetHPRatio());
		}''')
