#pragma once
#include <algorithm>
#include <cstdint>
#include <memory>

namespace NightcapItemXPAA {
constexpr int Family = 30202;
// RoF2 enumerates rank keys strictly below 49,999 when building its AA list.
constexpr int RankID = 49998;
constexpr int StringID = 50001;

// Invert the current 100%-focused AA award, not its fixed storage units.
// Round up to the first whole normal-XP amount that earns a complete point.
inline uint64_t ExperienceForPoint(uint64_t start, uint64_t end, int points_per_level)
{
	if (start == UINT32_MAX || end == UINT32_MAX || end <= start || points_per_level <= 0) { return 0; }
	const auto points = static_cast<uint64_t>(std::min(points_per_level, 1000));
	return (end - start) / points + ((end - start) % points != 0);
}

// Convert the entire activation snapshot without overflowing the XP product.
inline uint64_t ExperienceForPoints(uint64_t start, uint64_t end, int points_per_level, uint32_t points)
{
	const auto each = ExperienceForPoint(start, end, points_per_level);
	return points && each <= UINT64_MAX / points ? each * points : 0;
}

// This native-only catalog entry has no SQL migration. Refuse collisions rather
// than replacing content. Keep it loaded when training is disabled so earned
// ownership can still be resolved and saved.
template <typename Abilities, typename Ranks>
bool Install(Abilities &abilities, Ranks &ranks)
{
	if (abilities.count(Family) || ranks.count(RankID)) { return false; }
	for (const auto &entry : abilities) {
		if (entry.second->first_rank_id == RankID) { return false; }
	}
	for (const auto &entry : ranks) {
		if (entry.second->next_id == RankID) { return false; }
	}
	using Ability = typename Abilities::mapped_type::element_type;
	using Rank = typename Ranks::mapped_type::element_type;
	auto a = std::make_unique<Ability>();
	auto r = std::make_unique<Rank>();
	a->id = Family; a->name = "Item Attunement"; a->category = 1;
	a->classes = 0x3fffe; a->races = 0xffff; a->deities = 0x1ffff;
	a->drakkin_heritage = 0x7f; a->status = 0; a->type = 1; a->charges = 0; // General tab: the native list uses type - 1.
	a->grant_only = false; a->reset_on_death = false; a->auto_grant_enabled = false;
	a->first_rank_id = RankID; a->first = nullptr;
	r->id = RankID; r->upper_hotkey_sid = r->lower_hotkey_sid = StringID;
	r->title_sid = r->desc_sid = StringID; r->cost = 0; r->level_req = 1;
	r->spell = 8; // presentation marker only; activation never casts this spell
	r->spell_type = 0; r->recast_time = 0; r->prev_id = r->next_id = -1;
	r->prev = r->next = nullptr; r->current_value = 1; r->expansion = 0;
	r->total_cost = 0; r->base_ability = nullptr;
	abilities.emplace(Family, std::move(a));
	ranks.emplace(RankID, std::move(r));
	return true;
}
}
