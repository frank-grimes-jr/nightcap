from setup import *
base=Path('server-mods/code')
files=['common/kunark_sustain.h']+['zone/'+n+'.cpp' for n in ['client_mods','attack','effects','spells','spell_effects']]
for f in files:
 assert run(b,'cat',w+'/source/'+f).replace(b'\r\n',b'\n')==(base/f).read_bytes().replace(b'\r\n',b'\n'),f
def change(n,old,new,count=1):
 p=base/files[n];s=p.read_text()
 assert s.count(old)==count,(p,old,s.count(old))
 p.write_text(s.replace(old,new))
change(0,'return 3 * Points(pieces);','return 5 * Points(pieces);')
change(0,'int Equipped(Client *c);',"""int Equipped(Client *c, Mob *opponent = nullptr);

// Stock spells reviewed for the single-target Kunark rotations.
inline bool Direct(uint16_t id)
{
	return id == 71 || id == 510 || id == 671 || id == 1586 || id == 1607 ||
		id == 1613 || id == 1618 || id == 1637 || id == 1640 || id == 1658 ||
		id == 1661 || id == 1663 || id == 1698 || id == 1769 || id == 1638;
}
inline bool Periodic(uint16_t id)
{
	return id == 259 || id == 436 || id == 1508 || id == 1590 || id == 1601 ||
		id == 1615 || id == 1620;
}
inline bool Support(uint16_t id)
{
	return id == 9 || id == 15 || id == 17 || id == 95 || id == 96 || id == 1518 || id == 1519;
}
inline int Preserve(int cost, int pieces, bool support)
{
	return cost > 0 ? cost - cost * Points(pieces) * (support ? 3 : 5) / 100 : cost;
}
inline int64_t SpellDamage(int64_t value, int pieces)
{
	return value < 0 ? value + value * Points(pieces) * 4 / 100 : value;
}
inline int Melee(int pieces) { return Points(pieces) * 2; }
inline bool Elemental(uint16_t id) { return id >= 1671 && id <= 1678; }""")
change(1,'int KunarkSustain::Equipped(Client *c)\n{\n\tif (!Encounter(c, nullptr))','int KunarkSustain::Equipped(Client *c, Mob *opponent)\n{\n\tif (!Encounter(c, opponent))')
change(2,"""	if (IsClient() && defender && skill != EQ::skills::SkillArchery &&
		skill != EQ::skills::SkillThrowing && FindBuff(4499) &&
		KunarkSustain::Encounter(CastToClient(), defender)) {
		damage_bonus_mod += KunarkSustain::DefensiveOffset;
	}""","""	if (defender && defender->IsNPC() && KunarkSustain::Raid(zone->GetZoneID(), defender->GetNPCTypeID()) &&
		skill != EQ::skills::SkillArchery && skill != EQ::skills::SkillThrowing) {
		if (IsClient()) {
			damage_bonus_mod += KunarkSustain::Melee(KunarkSustain::Equipped(CastToClient(), defender));
			if (FindBuff(4499) && KunarkSustain::Encounter(CastToClient(), defender)) {
				damage_bonus_mod += KunarkSustain::DefensiveOffset;
			}
		} else if (IsNPC() && IsPet() && KunarkSustain::Elemental(CastToNPC()->GetPetSpellID())) {
			auto *owner = GetNightcapPetOwner();
			if (owner && owner->IsClient()) {
				damage_bonus_mod += KunarkSustain::Melee(KunarkSustain::Equipped(owner->CastToClient(), defender));
			}
		}
	}""".replace('if (defender','if (zone && defender'))
p=base/files[3];s=p.read_text()
for n in ['\t\t\t','\t']:
 old=n+'if (heroic) { value = GetNightcapHeroicSpellValue(spell_id, value, false); }'
 s=s.replace('\n'+old,'\n'+old+'\n'+n+"""if (heroic && IsClient() && target && KunarkSustain::Direct(spell_id)) {
@	value = KunarkSustain::SpellDamage(value, KunarkSustain::Equipped(CastToClient(), target));
@}""".replace('@',n))
j=s.index('\n\treturn value;\n}',s.index('int64 Mob::GetActDoTDamage'))
s=s[:j]+"""
	if (from_buff_tic && IsClient() && KunarkSustain::Periodic(spell_id)) {
		value = KunarkSustain::SpellDamage(value, KunarkSustain::Equipped(CastToClient(), target));
	}"""+s[j:]
p.write_text(s)
change(4,"""		if (spell_id == 1518 && IsClient() && slot < CastingSlot::MaxGems &&
			target_id == GetID() && GetHPRatio() < 35 &&
			KunarkSustain::Encounter(CastToClient(), nullptr)) {
			mana_cost = KunarkSustain::RemedyCost(mana_cost, GetHPRatio());
		}""","""		if (IsClient() && slot < CastingSlot::MaxGems && mana_cost > 0) {
			const bool support = target_id == GetID() && KunarkSustain::Support(spell_id);
			auto *opponent = !support && (KunarkSustain::Direct(spell_id) || KunarkSustain::Periodic(spell_id))
				? entity_list.GetMob(target_id) : nullptr;
			if (support || opponent) {
				if (support && spell_id == 1518 && KunarkSustain::Encounter(CastToClient(), nullptr)) {
					mana_cost = KunarkSustain::RemedyCost(mana_cost, GetHPRatio());
				}
				mana_cost = KunarkSustain::Preserve(mana_cost, KunarkSustain::Equipped(CastToClient(), opponent), support);
			}
		}""")
for typ,id in [('Poison',95),('Disease',96)]:
 old=f"""						if (Calculate{typ}Counters(buffs[j].spellid) == 0)
							continue;"""
 change(5,old,old+f"""
						// Finish one nearly cleared raid debuff without carrying extra counters forward.
						if (caster == this && IsClient() && spell_id == {id} && effect_value > 0 &&
							buffs[j].counters == static_cast<uint32>(effect_value + 1)) {{
							auto *source = entity_list.GetMob(buffs[j].casterid);
							if (source && KunarkSustain::Equipped(CastToClient(), source) > 0) {{
								++effect_value;
							}}
						}}""")
for file in files:put(b,w+'/source/'+file,(base/file).read_bytes())
print(run(b,'sh','-c',f'cd {w};ninja -C build -j3 zone >combined.log 2>&1;grep -m4 "error:" combined.log;tail -2 combined.log;sha256sum build/bin/zone').decode())
