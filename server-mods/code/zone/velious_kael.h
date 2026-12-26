#pragma once

#include <cstdint>

// The original public foyer and the Ashen Compact keep their existing routes.
// This shared, persistent Kael uses the same zone file and its own spawn timers.
namespace VeliousKael {
inline constexpr uint16_t ZoneID = 113, Instance = 30113;
inline constexpr char StockCriteria[] =
	"zone='kael' AND version=0 AND min_expansion=2 AND max_expansion=-1 "
	"AND BINARY content_flags='nightcap_kael_stock_disabled' AND content_flags_disabled IS NULL";
inline constexpr bool Stock(uint32_t area, uint32_t instance)
{
	return area == ZoneID && instance == Instance;
}

template <typename Point>
void Route(Point &p, uint32_t area, uint32_t instance, int version, int release)
{
	if (version || release != 2) { return; }
	if (Stock(area, instance) && p.target_zone_id == 30 && !p.target_zone_instance) {
		// Original PEQ lines 879 and 880, preserved in warhelm/secondary-content.json.
		if (p.number == 1) {
			p.target_zone_id = 119;
			p.target_x = -5043; p.target_y = -561; p.target_z = -195; p.target_heading = 128;
		} else if (p.number == 2) {
			p.target_zone_id = 116;
			p.target_x = 7020; p.target_y = -6248; p.target_z = -299; p.target_heading = 381;
		}
	} else if (p.target_zone_id == ZoneID && !p.target_zone_instance &&
		(((area == 116 || area == 119) && p.number == 2) || (area == 114 && p.number == 43))) {
		p.target_zone_instance = Instance;
		// Skyshrine's stock landing has no ground. Use the Wakening side.
		if (area == 114) {
			p.target_x = 3190; p.target_y = -133; p.target_z = -395; p.target_heading = 384;
		}
	}
}
}
