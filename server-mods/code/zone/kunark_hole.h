#pragma once

#include <algorithm>
#include <cstdint>
#include <iterator>

namespace KunarkHole {
inline bool Active(int zone_id, int instance_id, int version, int expansion)
{
	return zone_id == 39 && instance_id == 0 && version == 0 && expansion >= 1 && expansion <= 5;
}

struct Entry {
	uint32_t npc, chance;
};

struct Pool {
	uint32_t group;
	Entry entries[3];
};

struct Home {
	uint32_t spawn, group;
	float x, y, z, heading;
	uint32_t grid, seconds, variance;
};

#include "kunark_hole_data.h"

inline const Home *Find(uint32_t spawn)
{
	auto h = std::lower_bound(std::begin(Homes), std::end(Homes), spawn,
		[](const Home &home, uint32_t id) { return home.spawn < id; });
	return h != std::end(Homes) && h->spawn == spawn ? h : nullptr;
}

inline bool RetiredSpawn(uint32_t spawn)
{
	return std::binary_search(std::begin(Retired), std::end(Retired), spawn);
}

inline const Pool *FindPool(uint32_t group)
{
	if (group < Pools[0].group || group - Pools[0].group >= std::size(Pools)) {
		return nullptr;
	}
	return &Pools[group - Pools[0].group];
}

// Both the complete list and the partial lookup during a resume use this projection.
// Leave unrecognized IDs, existing support, Yael and the corrected Keeper wholly native.
template<class Rows>
void Layout(Rows &rows)
{
	rows.erase(std::remove_if(rows.begin(), rows.end(), [](const auto &s) {
		return RetiredSpawn(s.id);
	}), rows.end());
	for (auto &s : rows) {
		if (const auto h = Find(s.id)) {
			s.spawngroupID = h->group;
			s.x = h->x;
			s.y = h->y;
			s.z = h->z;
			s.heading = h->heading;
			s.pathgrid = h->grid;
			// Never inherit a grave marker's lying-down pose. Jaeil sits in his cell.
			if (s.id != 15848) { s.animation = 0; }
			s.respawntime = h->seconds;
			s.variance = h->variance;
		}
	}
}

// Three guaranteed public guards become one shared camp. Preserve the
// previous aggregate epic supply without introducing extra XP spawns.
template<class Npc>
void GuardTome(Npc &npc, uint32_t spawn, uint32_t group)
{
	constexpr uint32_t tome = 14382;
	if (spawn == 15782 && group == Find(15782)->group && npc.GetNPCTypeID() == 39024 &&
		npc.GetLoottableID() == 12313 && !npc.IsResumedFromZoneSuspend() && !npc.HasItem(tome)) {
		npc.AddItem(tome, 1, false);
	}
}

template<class Timers>
void TimersForPublicHole(Timers &times)
{
	// Merge the two scale camps without a free kill. Bound an old trash
	// variance underflow (21600 on a 1200-second base) to one normal cycle.
	times[15849] = std::max(times[15849], times[16078]);
	times[15711] = std::min<uint32_t>(times[15711], 1200000);
}

// On a later era change, backfill from the then-current database rows.
template<class Rows>
void DiscardPublicGroups(Rows &rows)
{
	rows.erase(std::remove_if(rows.begin(), rows.end(), [](const auto &s) {
		return !s.is_corpse && !s.is_zone && s.spawn2_id && FindPool(s.spawngroup_id);
	}), rows.end());
}

// A saved incompatible occupant is never converted in place. Native backfill
// spawns a fresh roll on its original timer, without borrowing loot, HP or buffs.
template<class Rows>
void Restore(Rows &rows)
{
	rows.erase(std::remove_if(rows.begin(), rows.end(), [](const auto &s) {
		if (s.is_corpse || s.is_zone || !s.spawn2_id || !s.spawngroup_id) {
			return false;
		}
		if (RetiredSpawn(s.spawn2_id)) {
			return true;
		}
		const auto h = Find(s.spawn2_id);
		if (!h) {
			return false;
		}
		const auto &entries = FindPool(h->group)->entries;
		if (s.npc_id && std::none_of(std::begin(entries), std::end(entries),
			[&](const Entry &entry) { return s.npc_id == entry.npc; })) {
			return true;
		}
		return false;
	}), rows.end());
	for (auto &s : rows) {
		if (s.is_corpse || s.is_zone || !s.spawngroup_id) {
			continue;
		}
		const auto h = Find(s.spawn2_id);
		if (h && s.spawngroup_id != h->group) {
			s.spawngroup_id = h->group;
			s.x = h->x;
			s.y = h->y;
			s.z = h->z;
			s.heading = h->heading;
			s.grid = h->grid;
			if (s.spawn2_id != 15848) { s.anim = 0; }
			s.current_waypoint = 0;
			s.respawn_time = h->seconds;
			s.variance = h->variance;
		}
	}
}
}
