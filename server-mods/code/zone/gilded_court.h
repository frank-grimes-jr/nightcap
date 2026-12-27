#pragma once

#include <chrono>
#include <cmath>
#include <cstdint>

// A private, permanent instance per world. Never make this a global routing override.
namespace GildedCourt {
inline constexpr uint32_t Hall = 708, Tunnel = 22, Room = 30708, Version = 71;
inline constexpr uint32_t EntryDoor = 999842, ExitDoor = 999843;
struct Landing {
	uint32_t area, instance;
	float x, y, z, heading;
};
inline constexpr Landing Inside{Hall, Room, 308.336f, -126.436f, -23.286f, 192.f};
inline constexpr Landing Outside{Tunnel, 0, -53.f, -1762.f, 3.75f, 0.f};

inline constexpr bool Here(uint32_t area, uint32_t instance, uint32_t version)
{
	return area == Hall && instance == Room && version == Version;
}

inline constexpr bool Market(uint32_t area, uint32_t instance, uint32_t version)
{
	return area == Tunnel && !instance && !version;
}

inline uint64_t Millis()
{
	return std::chrono::duration_cast<std::chrono::milliseconds>(
		std::chrono::steady_clock::now().time_since_epoch()).count();
}

inline bool InGallery(float x, float y, float z)
{
	// EQG vertices are in /loc order. The gallery runs diagonally NW.
	const float across = ((x - 314.7f) + (y + 132.8f)) * 0.70710678f;
	const float along = ((x - 314.7f) - (y + 132.8f)) * 0.70710678f;
	return std::abs(across) <= 26.f && along >= -26.f && along <= 185.f &&
		z >= -32.f && z <= 27.f;
}

inline bool Door(uint32_t dbid, uint32_t door, uint32_t area, uint32_t instance, uint32_t version,
	float x, float y, float z)
{
	const bool entering = dbid == EntryDoor && door == 222 && Market(area, instance, version);
	const bool leaving = dbid == ExitDoor && door == 223 && Here(area, instance, version);
	return (entering || leaving) && std::abs(x - (entering ? -53.f : 300.558f)) < 0.05f &&
		std::abs(y - (entering ? -1780.f : -118.658f)) < 0.05f &&
		std::abs(z - (entering ? 0.f : -27.028f)) < 0.05f;
}

inline bool Authorize(uint64_t deadline, uint64_t now, bool solicited, uint32_t requested,
	uint32_t area, uint32_t instance, uint32_t version, uint32_t dest, uint32_t dest_instance)
{
	if (!deadline || deadline < now || !solicited || requested != dest) { return false; }
	return (Market(area,instance,version) && dest == Hall && dest_instance == Room) ||
		(Here(area,instance,version) && dest == Tunnel && !dest_instance);
}
} // namespace GildedCourt
