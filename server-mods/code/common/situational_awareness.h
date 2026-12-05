#pragma once

#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <ctime>

namespace NightcapAwareness {

constexpr unsigned Family = 17786;
constexpr int Cells = 7;
constexpr unsigned PageSize = 8;

inline float Range(unsigned rank, unsigned skill, unsigned class_multiplier)
{
	if (!rank) {
		return 0;
	}
	const float trained = static_cast<float>(skill) * class_multiplier;
	return std::max(300.0f, trained) + 100.0f * std::min(rank, 5u);
}

inline int Cell(float offset, float radius)
{
	return std::clamp(static_cast<int>((1.0f - offset / radius) * (Cells * 0.5f)), 0, Cells - 1);
}

struct Contact {
	std::uint16_t id = 0;
	std::uint32_t npc_type = 0;
	std::time_t spawned = 0;
};

struct Selection {
	std::array<Contact, PageSize> contacts{};
	std::uint32_t zone = 0;
	int instance = 0;
	std::chrono::steady_clock::time_point expires{};
};

}
