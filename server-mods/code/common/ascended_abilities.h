#pragma once
#include <cstdint>

namespace Ascended {
enum Effect : uint16_t {
	Covenant = 44400, Shadowstep, Expose, Encore, Purify, Escape, Will
};
struct Ability {
	uint32_t item;
	Effect spell;
	int slot, level, classes, reuse, group, seconds, hits;
};
inline constexpr Ability abilities[] = {
	{604522, Covenant,   2, 45,    16,  90, -1, 18, 1},
	{604555, Shadowstep,18, 45,   256,  45, -1, 12, 1},
	{604550, Expose,     2, 45,   256,  60, -1, 18, 3},
	{604559, Encore,     7, 45,   128, 120, -1,  0, 0},
	{605712, Purify,     3, 45, 65535, 180, -1,  0, 0},
	{604542, Escape,    19, 45,     8, 120, -1, 12, 0},
	{960399, Will,       3, 46, 65535, 300, 91, 18, 1}
};

constexpr const Ability *Find(uint32_t id)
{
	return id >= Covenant && id <= Will ? &abilities[id - Covenant] : nullptr;
}

template<class Item>
bool Matches(const Ability& a, const Item& item, uint32_t slot, int level)
{
	return item.ID == a.item && item.Click.Effect == a.spell && item.Click.Type == 4 &&
		item.Classes == uint32_t(a.classes) && slot == uint32_t(a.slot) && level >= a.level &&
		item.Click.Level2 == a.level && item.MaxCharges == -1 && !item.CastTime &&
		item.RecastDelay == uint32_t(a.reuse) && item.RecastType == a.group;
}

constexpr int Shield(int64_t restored)
{
	return restored <= 0 ? 0 : restored >= 600 ? 300 : int(restored / 2);
}

template<class Damage, class Pool>
void Absorb(Damage& damage, Pool& pool)
{
	if (damage <= 0 || pool <= 0) { return; }
	const int used = damage < pool ? int(damage) : int(pool);
	pool -= used;
	damage -= used;
}

template<class Damage, class Hits>
bool Pierce(Damage& damage, Hits& hits)
{
	if (damage <= 0 || hits <= 0) { return false; }
	damage += damage / 5;
	--hits;
	return true;
}

constexpr int Speed(int ordinary)
{
	return ordinary < 0 || ordinary > 60 ? ordinary : 60;
}

constexpr bool Song(bool own, bool bard, bool beneficial, bool charm, int ticks)
{
	return own && bard && beneficial && !charm && ticks > 0 && ticks < 32765;
}
}
