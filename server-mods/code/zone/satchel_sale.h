#pragma once

#include "common/sale_satchel.h"
#include <chrono>
#include <string>
#include <vector>

namespace NightcapSale {
using Clock = std::chrono::steady_clock;

// Reserve paired affirmative/negative response IDs, distinct from quest popups.
inline constexpr uint32_t PopupBase = 0x5a000000;
inline bool IsResponse(uint32_t id) { return (id & 0xff000000) == PopupBase; }

struct Line {
	int16_t slot;
	std::string match;
	uint32_t units;
	uint64_t price;
	bool operator==(const Line &other) const
	{
		return slot == other.slot && match == other.match && units == other.units && price == other.price;
	}
};

struct Review {
	uint32_t accept = 0;
	uint16_t merchant = 0;
	Clock::time_point expires{};
	std::string bag;
	std::vector<Line> contents;

	bool Matches(const Review &next) const
	{
		return merchant == next.merchant && bag == next.bag && contents == next.contents;
	}
};
}
