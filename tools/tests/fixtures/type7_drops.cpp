// Insert the production award and AddLootDrop tier selection into these deterministic stubs.
#include "common/type7_drops.h"
#include "common/item_xp_eligibility.h"
#include <cassert>
#include <string>
using uint32 = uint32_t;
constexpr int LootTierLegendaryChance = 700, LootTierEpicChance = 500, LootTierRareChance = 2000;
#define RuleI(group, key) key

struct Zone {
	int id = 89, version = 0;
	int GetZoneID() const { return id; }
	int GetInstanceVersion() const { return version; }
	struct {
		int quarter = 0, draw = 0, quality = 10000, calls = 0;
		int Int(int low, int high) {
			++calls;
			if (low == 0 && high == 3) { return quarter; }
			assert(high == low + 9999);
			return low ? quality : draw;
		}
	} random;
} instance, *zone = &instance;
namespace NightcapDungeon {
	bool campaign = false;
	bool Campaign() { return campaign; }
}
struct WorldContentService {
	static WorldContentService *Instance() { static WorldContentService wc; return &wc; }
	int era = 1;
	int GetCurrentExpansion() const { return era; }
};
namespace EQ {
	struct ItemData {
		uint32_t ID = 0, Slots = 0, AugType = 64, ReqLevel = 0;
		int ItemType = 54, BagSlots = 0, ItemClass = 0;
		bool Stackable = false, NoRent = true;
		std::string Name;
	};
}
struct {
	EQ::ItemData items[192];
	uint32_t missing = 0;
	const EQ::ItemData* GetItem(uint32_t id) const {
		if (!NightcapType7::IsReward(id) || id == missing) { return nullptr; }
		return &items[(id % 200000 - 186400) * 4 + id / 200000];
	}
} database;
struct LootdropEntriesRepository {
	int item_charges = 0, equip_item = 1;
	static LootdropEntriesRepository NewNpcEntity() { return {}; }
};
enum class SpecialAbility { AggroImmunity, BeingAggroImmunity, HarmFromClientImmunity };
struct NPC {
	int level = 55, body = 1, cls = 1, id = 89123, spawn = 77, blocked = -1;
	bool rareFlag = false, raid = false;
	uint32_t result = 0;
	int GetLevel() const { return level; }
	int GetBodyType() const { return body; }
	int GetClass() const { return cls; }
	int GetNPCTypeID() const { return id; }
	int GetSpawnPointID() const { return spawn; }
	bool GetSkipGlobalLoot() const { return blocked == 0; }
	bool IsQueuedForCorpse() const { return blocked == 1; }
	bool HasOwner() const { return blocked == 2; }
	bool IsMerc() const { return blocked == 3; }
	bool GetSwarmInfo() const { return blocked == 4; }
	bool GetSwarmOwner() const { return blocked == 5; }
	bool GetInvul() const { return blocked == 6; }
	bool GetSpecialAbility(SpecialAbility a) const { return blocked == 7 + static_cast<int>(a); }
	bool IsRareSpawn() const { return rareFlag; }
	bool IsRaidTarget() const { return raid; }
	void AddLootDrop(const EQ::ItemData *item2, LootdropEntriesRepository entry, bool wear) {
		assert(!result && !wear && !entry.equip_item && entry.item_charges == 1);
		// INSERT_TIER_ROLL
		result = item2->ID;
	}
};
// INSERT_AWARD

int main()
{
	using namespace NightcapType7;
	// INSERT_CATALOG
	for (const auto &item : database.items) {
		assert(IsReward(item.ID));
		assert(NightcapItemXP::Family(&item, [](uint32_t id) { return database.GetItem(id); }) == int(item.ID / Step));
		assert(NightcapUpgrade::BoxCopies(item.ID) == (item.ID < Step ? 3u : item.ID < 3*Step ? 4u : 0u));
	}
	for (auto id : {186399u, 186448u, 786448u, 986400u, 963200u}) { assert(!IsReward(id)); }
	for (int b = 0; b < 5; ++b) {
		for (int kind = 0; kind < 3; ++kind) {
			int counts[8]{};
			for (int i = 0; i < 10000; ++i) {
				NPC n;
				n.level = Levels[b]; n.rareFlag = kind == 1; n.raid = kind == 2;
				bool rolled = false;
				zone->random.calls = 0;
				zone->random.draw = i;
				AwardType7(n, false, rolled);
				AwardType7(n, false, rolled);
				assert(rolled && zone->random.calls == (n.result ? 2 : 1));
				if (n.result) {
					assert(n.result >= First && n.result < First + 40);
					assert(int(n.result - First) / 8 == b);
					++counts[(n.result - First) % 8];
				}
			}
			const int weights[] = {16,16,16,16,16,8,6,6};
			for (int j = 0; j < 8; ++j) { assert(counts[j] == (kind ? 6 : 2) * weights[j]); }
		}
	}
	zone->random.draw = 0;
	zone->id = 108;
	for (int id = 108500; id <= 108517; ++id) {
		const bool dragon = (id >= 108509 && id <= 108513) || id == 108517;
		const bool eligible = id <= 108513 || id == 108517;
		int stones[8]{}, opals[8]{};
		for (int i = 0; i < 10000; ++i) {
			for (int q = 0; q < 4; ++q) {
				NPC mob;
				mob.level = 60; mob.id = id; mob.raid = dragon; mob.rareFlag = id == 108502;
				zone->random.calls = 0; zone->random.draw = i; zone->random.quarter = q;
				bool used = false;
				AwardType7(mob, false, used);
				AwardType7(mob, false, used);
				assert(used && zone->random.calls == (mob.result ? (eligible ? 3 : 2) : 1));
				if (!mob.result) { continue; }
				const bool upgraded = eligible && !q;
				assert(mob.result == Select(4, dragon || mob.rareFlag, i) + (upgraded ? 8 : 0));
				++(upgraded ? stones : opals)[(mob.result - First) % 8];
			}
		}
		const int weights[] = {16,16,16,16,16,8,6,6};
		for (int j = 0; j < 8; ++j) {
			const int expected = (dragon || id == 108502 ? 6 : 2) * weights[j];
			assert(stones[j] == (eligible ? expected : 0));
			assert(stones[j] + opals[j] == 4 * expected);
		}
	}
	assert(!DragonstoneSource(89, 108510, 4) && !DragonstoneSource(108, 108048, 4));
	assert(!DragonstoneSource(108, 108500, 3) && !DragonstoneSource(108, 108518, 4));
	zone->random.draw = 0; zone->random.quarter = 0;
	NPC boss; boss.id = 108510; boss.raid = true; boss.level = 66;
	bool spent = false;
	database.missing = 786440;
	AwardType7(boss, false, spent);
	assert(spent && !boss.result);
	database.missing = 0;
	zone->id = 89;
	int qualities[4]{};
	for (int i = 1; i <= 10000; ++i) {
		zone->random.quality = i;
		bool rolled = false;
		NPC n;
		AwardType7(n, false, rolled);
		assert(n.result % Step == 186432);
		++qualities[n.result / Step];
	}
	assert(qualities[0]==6800 && qualities[1]==2000 && qualities[2]==500 && qualities[3]==700);
	NPC n;
	auto reject = [&](bool excluded = false) {
		bool rolled = false;
		zone->random.calls = 0;
		AwardType7(n, excluded, rolled);
		assert(!rolled && !n.result && !zone->random.calls);
	};
	reject(true);
	for (int k = 0; k < 10; ++k) { n.blocked = k; reject(); }
	n = NPC{};
	for (int b : {11,60,66,67}) { n.body = b; reject(); }
	n = NPC{}; n.cls = 17; reject(); n.cls = 0; reject();
	n = NPC{}; n.spawn = 0; reject();
	n = NPC{}; n.id = 900000; reject(); n.id = 0; reject();
	n = NPC{}; n.level = 0; reject();
	n = NPC{}; zone->version = 1; reject(); zone->version = 0;
	NightcapDungeon::campaign = true; reject(); NightcapDungeon::campaign = false;
	zone->id = 202; reject(); zone->id = 89;
	WorldContentService::Instance()->era = 0; reject(); WorldContentService::Instance()->era = 1;
	for (int i = 0; i < 4; ++i) {
		database.missing = 186432 + i * Step;
		bool rolled = false;
		AwardType7(n, false, rolled);
		assert(rolled && !n.result);
	}
	database.missing = 0;
	database.items[131].Slots = 0;
	bool rolled = false;
	AwardType7(n, false, rolled);
	assert(rolled && !n.result);
}
