#pragma once
#include <cstdint>
#include "velious_classes.h"

namespace NightcapTunnel {
// Fixed Classic slots are shared by every character. Reserve the appended
// slots even when hidden so buybacks and market quotes cannot alias them.
inline constexpr uint32_t ClassicSlots[] = {4,164,66,64,66,236,5,63,4,165,176,204,181,275,71,3};
inline constexpr bool IsClassMerchant(uint32_t merchant)
{
	return merchant >= 99300 && merchant <= 99315;
}

inline constexpr bool IsKunarkStock(uint32_t merchant, uint32_t slot)
{
	return IsClassMerchant(merchant) && slot > ClassicSlots[merchant-99300] &&
		slot <= NightcapVelious::KunarkLastSlot[merchant-99300];
}

// Fixed offers only. A displaced or unknown extension slot must fail closed,
// including requests sent with a stale merchant window.
inline constexpr bool AllowsStock(uint32_t merchant, uint32_t slot, uint32_t item, int era)
{
	if (!IsClassMerchant(merchant)) { return true; }
	if (slot == 0) { return false; }
	for (const auto &offer : NightcapVelious::Stock) {
		if (offer.merchant == merchant && (offer.item == item || offer.slot == slot)) {
			return era >= 2 && offer.slot == slot && offer.item == item;
		}
	}
	return slot <= ClassicSlots[merchant-99300] || (era >= 1 && IsKunarkStock(merchant, slot));
}
}
