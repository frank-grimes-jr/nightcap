#pragma once
#include <algorithm>
#include <cstdint>
#include <set>
#include <vector>

namespace NightcapAAClock {
constexpr int Capacity = 100;
// Internal catalog marker. The RoF2 encoder sends a zero-length timer list.
constexpr int Unassigned = Capacity;

struct Assignment { int slot; int displaced; };

// Only used if this client's held classes exceed the physical clock count.
// These assignments live for one session. Persistent timers are keyed by AA.
struct Projection {
	std::vector<int> owners;
	std::set<int> pending;
	uint64_t retry_at = 0;

	int Slot(int family) const
	{
		const auto it = std::find(owners.begin(), owners.end(), family);
		return it == owners.end() ? Unassigned : static_cast<int>(it - owners.begin());
	}

	template <class Remaining>
	Assignment Assign(int family, uint64_t now, Remaining remaining)
	{
		const int current = Slot(family);
		if (current != Unassigned) { return {current, 0}; }
		if (owners.size() < Capacity) {
			owners.push_back(family);
			return {static_cast<int>(owners.size()) - 1, 0};
		}
		uint32_t earliest = UINT32_MAX;
		for (int slot = 0; slot < Capacity; ++slot) {
			const auto seconds = remaining(owners[slot]);
			if (!seconds) {
				const int displaced = owners[slot];
				owners[slot] = family;
				return {slot, displaced};
			}
			earliest = std::min(earliest, seconds);
		}
		pending.insert(family);
		const auto deadline = now + earliest;
		if (!retry_at || deadline < retry_at) { retry_at = deadline; }
		return {Unassigned, 0};
	}
};
}
