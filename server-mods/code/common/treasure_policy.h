#pragma once
#include <cstdint>
#include <cmath>
#include <initializer_list>

namespace NightcapTreasure {
constexpr uint32_t Tessa = 999840;
constexpr uint32_t FirstGuardian = 999850;
constexpr uint32_t Revision = 2026122601;
struct Tier {
	const char *name;
	int level, era;
	uint32_t price, essence, gem_band;
};
constexpr Tier Tiers[] = {
	{"Weathered", 25, 0, 5000, 3, 1},
	{"Gilded", 45, 0, 10000, 8, 3},
	{"Royal", 55, 1, 25000, 15, 4}
};
struct Site {
	uint32_t zone_id;
	const char *zone_name, *clue;
	float x, y, z;
};
// Persistent site ordinals, in world XYZ. Never reorder a purchased route.
constexpr Site Sites[] = {
	{21,"West Commonlands","I lost a mule to spiders. I saved the silver.", -1033,-408,-49.1f},
	{21,"West Commonlands","My courier vanished north of the wagon road.", -1833,355,-51.5f},
	{34,"Northern Desert of Ro","The dunes swallowed a merchant's dowry.", -434,-689,12.3f},
	{34,"Northern Desert of Ro","A sandstorm stripped the caravan down to its axles.", 1067,-1043,23.7f},
	{15,"East Karana","Count three rolls of thunder before you break the seal.", -2400,-3120,3.8f},
	{15,"East Karana","Follow the old spider silk across the plains.", -1883,-2635,5.5f},
	{14,"South Karana","The aviaks left the iron box. Too heavy for wings.", -3027,-6757,0},
	{14,"South Karana","A lion slept on this spot for half a summer.", -1604,-5153,9.1f},
	{13,"North Karana","A brass weathervane is buried here with its maker.", 190,-2782,5.4f},
	{13,"North Karana","Look for the lost toll collector's last deposit.", 876,-2688,-5.7f},
	{50,"Mountains of Rathe","A giant's purse makes a fine strongbox.", 1775,239,131.0f},
	{50,"Mountains of Rathe","The ogres carried the vault north on six poles.", 1953,3329,1.9f},
	{30,"Everfrost Peaks","Chisel through the blue ice for a fur trader's fortune.", -423,2640,-60.2f},
	{30,"Everfrost Peaks","My compass froze solid. The gold stayed warm.", -3748,2063,-60.2f},
	{47,"The Feerrott","The river took the boat. The jungle took the cargo.", -2885,-801,-13.7f},
	{47,"The Feerrott","Beware the green shadow under the leaves.", -2440,783,-15.3f},
	{78,"Field of Bone","Someone buried a tribute beneath a carpet of ribs.", -443,-1581,-52.6f},
	{78,"Field of Bone","A forgotten legion still guards the paymaster's seal.", 176,-845,-52.6f},
	{86,"Dreadlands","The wolves never stray far from the scent of this hoard.", -4619,-617,24.8f},
	{86,"Dreadlands","The scorched lock bears a dragon's tooth mark.", -911,-446,-45.2f},
	{92,"Frontier Mountains","The burynai dug here first. They fled before opening it.", -1406,-821,-127.9f},
	{92,"Frontier Mountains","A mountain slipped and buried the entire shipment.", -2040,1312,69.9f},
	{93,"The Overthere","A captain buried his last cargo well inland.", -3240,-2860,81.5f},
	{93,"The Overthere","There is a velvet purse under the thorny roots.", -1606,-1560,-45.4f}
};
constexpr unsigned SitesPerTier = 8;
static_assert(sizeof(Sites)/sizeof(Site) == 3 * SitesPerTier);
constexpr bool Valid(unsigned tier, unsigned site)
{
	return tier < 3 && site / SitesPerTier == tier;
}
constexpr bool Eligible(unsigned tier, int level, int era)
{
	return tier < 3 && level >= Tiers[tier].level && era >= Tiers[tier].era;
}
inline bool Nearby(const Site &s, float x, float y, float z, float radius)
{
	const float dx = x-s.x, dy = y-s.y;
	return dx*dx+dy*dy <= radius*radius && std::abs(z-s.z) <= (radius>16 ? 45 : 12);
}
constexpr uint32_t Materials[3][4] = {
	{10031,10032,10034,10035}, {10036,10037,10053,16507}, {22503,10036,10037,10053}
};
// Non-raid, non-quest named equipment from the approved tunnel market pool.
constexpr uint32_t Equipment[3][6] = {
	{1401,1409,1412,2468,10141,10165}, {1360,1365,2406,4407,5500,10151},
	{5161,7222,9027,11974,14714,14722}
};
constexpr uint32_t Essence = 900000;
constexpr uint32_t GemBase(unsigned tier) { return 186400 + 8*Tiers[tier].gem_band; }
constexpr uint32_t Quality(unsigned tier, unsigned roll)
{
	return tier==0 ? (roll<75 ? 0 : 1) : tier==1 ? (roll<85 ? 1 : 2) : (roll<50 ? 1 : 2);
}
constexpr bool ValidPrize(unsigned tier, uint32_t id)
{
	if (tier>=3) { return false; }
	for (unsigned q : {Quality(tier,0),Quality(tier,99)}) {
		if (id>=GemBase(tier)+200000*q && id<GemBase(tier)+200000*q+8) { return true; }
	}
	for (auto item : Equipment[tier]) { if (item==id) { return true; } }
	return false;
}
}
