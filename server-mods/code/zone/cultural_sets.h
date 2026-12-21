#pragma once

#include "cultural_catalog.h"
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <iterator>
#include <string>

namespace CulturalArmor {
// Only the thirteen physical armor slots. Both wrists use one catalog slot mask.
template<class Player>
unsigned Count(Player& c)
{
	const auto mask = c.GetDeityBit();
	if (!mask || (mask & (mask - 1))) { return 0; }
	unsigned seen = 0, count = 0;
	for (int slot : {2, 3, 5, 6, 7, 8, 9, 10, 12, 17, 18, 19, 20}) {
		const auto* inst = c.GetInv().GetItem(slot);
		if (!inst || !inst->IsClassCommon()) { continue; }
		const auto* item = inst->GetItem();
		if (!item || item->Deity != mask || !(item->Slots & (1u << slot)) || (seen & item->Slots)) { continue; }
		const auto id = inst->GetID();
		const auto* p = std::lower_bound(std::begin(pieces), std::end(pieces), id,
			[](const Piece& piece, unsigned key) { return piece.id < key; });
		if (p == std::end(pieces) || p->id != id || p->mask != mask || p->slots != item->Slots ||
			!c.CanEquipItem(item) || c.GetLevel() < inst->GetItemRequiredLevel(true)) { continue; }
		seen |= p->slots;
		++count;
	}
	return count;
}

// The caller supplies the original ID of the active type 22 trophy.
template<class Player, class Stats, class Era>
unsigned Peak(Player& c, Stats& b, unsigned trophy, Era era)
{
	if (trophy < 963223 || trophy > 963228 || c.GetLevel() < 60 || era() < 1) { return 0; }
	unsigned seen = 0, count = 0;
	for (int slot : {2, 3, 5, 6, 7, 8, 9, 10, 12, 17, 18, 19, 20}) {
		const auto* inst = c.GetInv().GetItem(slot);
		if (!inst || !inst->IsClassCommon() ||
			!std::binary_search(std::begin(mastercrafted), std::end(mastercrafted), inst->GetID())) { continue; }
		const auto* item = inst->GetItem();
		if (!item || !(item->Slots & (1u << slot)) || (seen & item->Slots) ||
			(item->Deity && item->Deity != c.GetDeityBit()) || !c.CanEquipItem(item) ||
			c.GetLevel() < inst->GetItemRequiredLevel(true)) { continue; }
		for (int i = 0; i < 6; ++i) {
			if (item->AugSlotType[i] != 7 || !item->AugSlotVisible[i]) { continue; }
			const auto* gem = inst->GetAugment(i);
			if (!gem || !gem->IsClassCommon() || !gem->GetItem() ||
				!(gem->GetItem()->Slots & (1u << slot)) || c.GetLevel() < gem->GetItemRequiredLevel(true)) { continue; }
			const auto id = gem->GetID();
			if (id > 786444 || id % 200000 < 186440 || id % 200000 > 186444) { continue; }
			seen |= item->Slots;
			b.HP += 25;
			b.AC += 2;
			if (item->Mana > 0) { b.Mana += 20; }
			else { b.ATK += 4; }
			// Woven Platinum caster robes have direct Peak robe peers. Keep the
			// additional pools behind the active trophy and fitted stone.
			const auto host = inst->GetID();
			if (slot == 17 && (host == 624282 || host == 624294 || host == 624306)) {
				b.HP += 100;
				b.Mana += 110;
			}
			++count;
			break;
		}
	}
	return count;
}

enum class Effect {
	HP, Mana, ATK, AC, Heal, Spell, Regen, Clarity, Strength, DoTCrit, HealCrit, Leech, Valor
};
struct Bonus { Effect type; int amount; };
struct Set { unsigned mask; const char* name; Bonus tiers[4][2]; };
using E = Effect;
// Two effects per threshold. Zero means no second effect.
static constexpr Set sets[] = {
	{2, "Bertoxxulous", {{{E::HP, 60}, {E::Mana, 40}}, {{E::Spell, 20}}, {{E::Clarity, 2}}, {{E::DoTCrit, 3}}}},
	{4, "Brell Serilis", {{{E::HP, 75}}, {{E::AC, 12}}, {{E::Regen, 4}}, {{E::HP, 85}, {E::Strength, 5}}}},
	{8, "Cazic-Thule", {{{E::HP, 50}, {E::Mana, 50}}, {{E::ATK, 15}, {E::Spell, 10}}, {{E::Regen, 3}}, {{E::Spell, 15}, {E::DoTCrit, 1}}}},
	{16, "Erollisi Marr", {{{E::HP, 50}, {E::Mana, 50}}, {{E::Heal, 20}}, {{E::Regen, 3}, {E::Clarity, 2}}, {{E::HealCrit, 2}, {E::Mana, 50}}}},
	{32, "Bristlebane", {{{E::HP, 60}}, {{E::ATK, 20}}, {{E::Regen, 2}, {E::Clarity, 1}}, {{E::Strength, 10}, {E::AC, 10}}}},
	{64, "Innoruuk", {{{E::HP, 60}, {E::Mana, 40}}, {{E::ATK, 20}, {E::Spell, 10}}, {{E::Clarity, 2}}, {{E::Leech, 1}}}},
	{128, "Karana", {{{E::Mana, 80}}, {{E::Spell, 20}}, {{E::Clarity, 3}}, {{E::Mana, 75}, {E::Spell, 15}}}},
	{256, "Mithaniel Marr", {{{E::HP, 50}, {E::Mana, 50}}, {{E::Heal, 15}, {E::Strength, 10}}, {{E::Regen, 2}, {E::Clarity, 2}}, {{E::Valor, 1}}}},
	{512, "Prexus", {{{E::Mana, 75}}, {{E::Heal, 10}, {E::Spell, 15}}, {{E::Clarity, 2}}, {{E::AC, 10}, {E::Mana, 80}}}},
	{1024, "Quellious", {{{E::HP, 50}, {E::Mana, 50}}, {{E::AC, 10}, {E::Heal, 10}}, {{E::Clarity, 3}}, {{E::HP, 75}, {E::Regen, 2}}}},
	{2048, "Rallos Zek", {{{E::HP, 75}}, {{E::ATK, 25}}, {{E::Regen, 3}}, {{E::Strength, 15}, {E::ATK, 15}}}},
	{4096, "Rodcet Nife", {{{E::Mana, 80}}, {{E::Heal, 25}}, {{E::Clarity, 2}}, {{E::HealCrit, 3}}}},
	{16384, "The Tribunal", {{{E::HP, 70}}, {{E::AC, 10}, {E::ATK, 10}}, {{E::Regen, 3}}, {{E::Strength, 10}, {E::HP, 50}}}},
	{32768, "Tunare", {{{E::HP, 40}, {E::Mana, 60}}, {{E::Heal, 15}, {E::Spell, 10}}, {{E::Regen, 2}, {E::Clarity, 2}}, {{E::Heal, 15}, {E::Mana, 65}}}},
	{65536, "Veeshan", {{{E::HP, 60}, {E::Mana, 40}}, {{E::ATK, 15}, {E::AC, 5}}, {{E::Regen, 2}, {E::Clarity, 2}}, {{E::AC, 10}, {E::HP, 75}}}}
};

inline const Set* Find(unsigned mask)
{
	for (const auto& s : sets) {
		if (s.mask == mask) { return &s; }
	}
	return nullptr;
}

// Applied exactly once before CalcHeroicBonuses and ProcessItemCaps.
template<class Stats>
void Apply(Stats& b, unsigned mask, unsigned count, int level)
{
	const auto* s = Find(mask);
	if (!s || level <= 0) { return; }
	for (unsigned i = 0; i < 4 && 2 * (i + 1) <= count; ++i) {
		for (const auto bonus : s->tiers[i]) {
			const int n = (bonus.amount * std::min(level, 45) + 22) / 45;
			switch (bonus.type) {
			case E::HP: b.HP += n; break;
			case E::Mana: b.Mana += n; break;
			case E::ATK: b.ATK += n; break;
			case E::AC: b.AC += n; break;
			case E::Heal: b.HealAmt += n; break;
			case E::Spell: b.SpellDmg += n; break;
			case E::Regen: b.HPRegen += n; break;
			case E::Clarity: b.ManaRegen += n; break;
			case E::Strength:
				b.STR += n;
				b.HeroicSTR += n;
				b.STRCapMod += n;
				break;
			case E::DoTCrit: b.CriticalDoTChance += n; break;
			case E::HealCrit: b.CriticalHealChance += n; break;
			case E::Leech: b.MeleeLifetap += n; break;
			case E::Valor: break; // Only on a surviving melee hit.
			}
		}
	}
}

template<class Player, class Roll>
bool Valor(Player& c, std::uint32_t now, Roll roll)
{
	if (c.GetDeityBit() != 256 || c.GetHP() <= 0 || c.GetHP() >= c.GetMaxHP() || Count(c) < 8) { return false; }
	const char* key = "nightcap:cultural-valor";
	const auto last = c.GetEntityVariable(key);
	if (!last.empty() && now - static_cast<std::uint32_t>(std::strtoul(last.c_str(), nullptr, 10)) < 12000u) {
		return false;
	}
	if (!roll(6)) { return false; }
	c.SetEntityVariable(key, std::to_string(now));
	c.HealDamage(2 * std::min<int>(60, c.GetLevel()));
	return true;
}
}
