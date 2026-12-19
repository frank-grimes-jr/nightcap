#pragma once

#include <cstdint>

namespace NightcapRelics {
inline constexpr uint32_t BagID = 900630;
inline constexpr uint8_t Slots = 40;

template<class Item>
bool Accepts(const Item *item)
{
	if (!item || item->IsClassBag() || item->Click.Effect <= 0 || item->Click.Effect >= 65535) { return false; }
	// Click, expendable, equip-only and restricted click. Exclude procs and worn effects.
	const auto type = item->Click.Type;
	return type == 1 || type == 3 || type == 4 || type == 5;
}
}
