#pragma once

#include <cstdint>
#include "reliquary.h"

namespace NightcapSale {
inline constexpr uint32_t BagID = 900629;
inline constexpr uint8_t Slots = 200;
inline constexpr bool ManualBag(uint32_t id) { return id == BagID || id == NightcapRelics::BagID; }
}
