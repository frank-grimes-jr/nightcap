#include "common/kunark_single_roll.h"
#include "common/kunark_rewards.h"
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <random>
#include <vector>

using uint32 = uint32_t;
using uint8 = uint8_t;
#define RuleI(category, name) name
#define LogLootDetail(...) ((void)0)
int CurrentExpansion = 1;
uint32 GlobalLootMultiplier = 4;
namespace EQ {
struct ItemData {};
template<class T> bool ValueWithin(T n, T low, T high) { return low <= n && n <= high; }
template<class T> T ClampLower(T a, T b) { return std::max(a, b); }
}
struct {
	EQ::ItemData item;
	const EQ::ItemData *GetItem(uint32) { return &item; }
} database;
struct Entry { uint32 item_id; float chance; uint8 multiplier = 1; };
struct Link { uint32 lootdrop_id; uint8 droplimit, mindrop; float probability = 100; uint32 multiplier = 1; };
struct Zone {
	uint32 id = 0, instance = 0;
	int version = 0;
	struct {
		std::mt19937 gen{94009};
		double Real(double a, double b) { return std::uniform_real_distribution<double>(a, b)(gen); }
	} random;
	std::vector<Link> links;
	std::map<uint32, std::vector<Entry>> entries;
	uint32 GetZoneID() const { return id; }
	uint32 GetInstanceID() const { return instance; }
	int GetInstanceVersion() const { return version; }
	struct Drop { uint32 id; };
	Drop GetLootdrop(uint32 pool) { return {pool}; }
	const auto &GetLootdropEntries(uint32 pool) { return entries.at(pool); }
	const auto &GetLootTableEntries(uint32) const { return links; }
} fixture;
Zone *zone = &fixture;
struct NPC {
	uint32 npc, table;
	std::map<uint32, int> items;
	NPC(uint32 z, uint32 n, uint32 t) : npc(n), table(t) { zone->id=z; }
	uint32 GetNPCTypeID() const { return npc; }
	uint32 GetLoottableID() const { return table; }
	bool HasItem(uint32 id) const { return items.count(id)>0; }
	bool MeetsLootDropLevelRequirements(Entry, bool = false) { return true; }
	void UpdateEquipmentLight() {}
	void AddLootDrop(const EQ::ItemData *, Entry e) { ++items[e.item_id]; }
	void AddLootDropTable(uint32, uint8, uint8);
	void roll(bool is_global=false) {
		items.clear();
		const uint32 loottable_id=table;
		// INSERT LOOP
	}
};
// INSERT LOTTERY

int main()
{
	struct Case { uint32 zone, npc, table, pool, item; uint8 count; };
	const Case cases[] = {
		{83,83249,110009,175024,77614,1}, {89,89181,13355,22076,20526,1},
		{91,91090,1068,22277,17122,1}, {91,91097,14444,23064,69313,48},
		{91,91193,110059,175187,69935,1}, {96,96073,110127,176170,20687,1},
		{96,96089,14255,22643,20687,1}, {108,108517,87657,4877,11582,1}
	};
	for (auto c : cases) {
		NPC n(c.zone,c.npc,c.table);
		zone->entries[c.pool]={{c.item,100}};
		zone->links={{c.pool,c.count,c.count}};
		for (uint32 inst : {0u,42u}) {
			zone->instance=inst;
			n.roll(); assert(n.items[c.item]==1);
			n.roll(true); assert(n.items[c.item]==4*c.count);
			zone->version=1; n.roll(); assert(n.items[c.item]==4*c.count);
			zone->version=0;
			CurrentExpansion=0; n.roll(); assert(n.items[c.item]==4*c.count);
			CurrentExpansion=1;
			GlobalLootMultiplier=0; n.roll(); assert(n.items.empty());
			GlobalLootMultiplier=4;
			++n.table; n.roll(); assert(n.items[c.item]==4*c.count);
			--n.table;
		}
	}
	zone->instance=0;
	NPC sev(94,94009,4535);
	zone->links={{8662,2,2},{175129,1,1},{8663,4,4}};
	zone->entries[8662]={{11582,100}};
	zone->entries[175129]={{11582,100}};
	zone->entries[8663]={{19293,100}};
	sev.roll(); assert(sev.items[11582]==1 && sev.items[19293]==16);
	zone->entries[8662]={{17702,100}};
	sev.roll(); assert(sev.items[17702]==8 && sev.items[11582]==1);
	zone->entries[8662]={{11582,100}};
	NPC fabled(94,94142,89987);
	fabled.roll(); assert(fabled.items[11582]==12);
	assert(NightcapKunark::DragonMaterial(86,86014,3138,175048,11602));
	assert(NightcapKunark::DragonMaterial(91,91093,4475,175133,19071));
	assert(NightcapKunark::DragonMaterial(91,91090,1068,2172,11622));
	assert(NightcapKunark::DragonMaterial(96,96089,14255,8668,11583));
	assert(!NightcapKunark::DragonMaterial(96,96089,14255,8668,22812));
	NPC trak(89,89154,331);
	zone->links={{766,3,3},{990101,1,1,20},{764,2,2},{765,3,3},{23313,1,0,35}};
	for (auto l:zone->links) { zone->entries[l.lootdrop_id]={{l.lootdrop_id,100}}; }
	for (int seed=0;seed<1000;++seed) {
		zone->random.gen.seed(seed);
		trak.roll();
		const auto expected=trak.items;
		zone->instance=190;
		zone->random.gen.seed(seed);
		trak.roll();
		assert(trak.items==expected);
		assert(trak.items[766]==1 && trak.items[990101]<=1 && trak.items[764]==8 && trak.items[765]==12);
		zone->instance=0;
	}
	auto fail=[](){ assert(false); return 0; };
	assert(!NightcapKunark::Reward(1,89,42,0,18438,89154,331,fail));
	assert(!NightcapKunark::Reward(1,89,42,0,18439,89181,13355,fail));
	for (int roll=1;roll<=100;++roll) {
		auto rng=[roll](){return roll;};
		auto reward=NightcapKunark::Reward(1,89,42,0,18439,89154,331,rng);
		assert(reward==NightcapKunark::Reward(1,89,0,0,18439,89154,331,rng));
		assert(reward==(roll<=20 ? 7731u : roll<=40 ? 59904u : 0u));
	}
}
