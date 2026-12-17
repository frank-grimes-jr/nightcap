#pragma once
#include <cstdint>

namespace NightcapTunnel {
// Fixed Classic slots are shared by every character. Reserve the appended
// slots even when hidden so buybacks and market quotes cannot alias them.
inline constexpr uint32_t ClassicSlots[] = {4,164,66,64,66,236,5,63,4,165,176,204,181,275,71,3};
inline constexpr bool IsKunarkStock(uint32_t merchant, uint32_t slot) {
	return merchant >= 99300 && merchant <= 99315 && slot > ClassicSlots[merchant-99300];
}
}
