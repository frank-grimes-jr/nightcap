#include "aa_learning_items.h"
#include <cassert>
#include <cstdint>
#include <utility>

using int16 = int16_t;
namespace Chat { enum { Red, Yellow }; }
namespace EQ::item { enum { ItemEffectClick = 1, ItemEffectExpendable = 3 }; }
struct Item {
	uint32_t ScriptFileID = 3484, Classes = 8192, Races = 65535;
	int CastTime = 0, ReqLevel = 51;
	struct { int Effect = 11370, Type = 3, Level2 = 51; } Click;
};
struct Instance {
	uint32_t id = 37589;
	Item item;
	uint32_t GetID() const { return id; }
	const Item *GetItem() const { return &item; }
};
struct Inventory {
	Instance inst;
	bool present = true;
	const Instance *GetItem(int16) const { return present ? &inst : nullptr; }
	bool SupportsClickCasting(int16 slot) const { return slot == 23; }
};
struct Trade { bool With() const { return true; } };
struct Ability { bool grant_only = true; int first_rank_id = 1; };
struct Rank { Ability *base_ability; int id = 1; };
struct Zone {
	Ability ability;
	Rank rank{&ability};
	int family = 0, ordinal = 0;
	auto GetAlternateAdvancementAbilityAndRank(int f, int n) {
		family = f; ordinal = n;
		return std::make_pair(&ability, &rank);
	}
} game_zone;
Zone *zone = &game_zone;
unsigned GetPlayerRaceBit(unsigned bit) { return bit; }

struct Client {
	Inventory m_inv;
	Trade *trade = nullptr;
	bool client_data_loaded = true, m_multiclass_state_valid = true, m_pet_armor_transfer_valid = true;
	bool eligible = true, saved = true;
	int earned = 0, usable = 0, wallet = 0, writes = 0, level = 51;
	unsigned item_classes = 8192, base_race = 1;
	bool Connected() const { return true; }
	bool HasValidEarnedAAState() const { return true; }
	bool IsZoning() const { return false; }
	bool IsDead() const { return false; }
	bool IsCasting() const { return false; }
	bool IsStunned() const { return false; }
	bool IsMezzed() const { return false; }
	bool IsFeared() const { return false; }
	bool IsAIControlled() const { return false; }
	bool GetTradeskillObject() const { return false; }
	bool IsLooting() const { return false; }
	bool GetMerchantSessionEntityID() const { return false; }
	bool IsTrader() const { return false; }
	bool IsBuyer() const { return false; }
	void Message(int, const char *) {}
	int GetLevel() const { return level; }
	unsigned GetEquipClassBitmask() const { return item_classes; }
	unsigned GetBaseRace() const { return base_race; }
	int GetEarnedAACount(int) const { return earned; }
	int GetAA(int) const { return usable; }
	int Cost() const { return zone->family == 575 ? 3 * zone->ordinal : 0; }
	bool CanPurchaseAlternateAdvancementRank(Rank *, bool check_price, bool check_grant) const {
		assert(check_price && !check_grant);
		return eligible && wallet >= Cost();
	}
	bool FinishAlternateAdvancementPurchase(Rank *, bool ignore_cost, bool publish, int16 slot) {
		assert(!ignore_cost && publish && slot == 23);
		if (!saved) { return false; }
		++writes; ++earned; ++usable; wallet -= Cost();
		return true;
	}
	bool TryLearnAAFromItem(int16);
};

int main()
{
	Client c;
	c.m_inv.present = false; assert(!c.TryLearnAAFromItem(23));
	c.m_inv.present = true; c.m_inv.inst.id = 999; assert(!c.TryLearnAAFromItem(23));
	c.m_inv.inst.id = 37589;
	assert(c.TryLearnAAFromItem(2500) && !c.writes);
	c.level = 50; assert(c.TryLearnAAFromItem(23) && !c.writes);
	c.level = 51; c.item_classes = 1; assert(c.TryLearnAAFromItem(23) && !c.writes);
	c.item_classes |= 8192; c.eligible = false; assert(c.TryLearnAAFromItem(23) && !c.writes);
	c.eligible = true; c.saved = false; assert(c.TryLearnAAFromItem(23) && !c.writes);
	c.saved = true; c.m_inv.inst.item.ScriptFileID = 3485; assert(c.TryLearnAAFromItem(23) && !c.writes);
	c.m_inv.inst.item.ScriptFileID = 3484;
	assert(c.TryLearnAAFromItem(23) && c.writes == 1 && game_zone.family == 3208);
	assert(c.TryLearnAAFromItem(23) && c.writes == 1);
	const unsigned scrolls[] = {37589,37598,37373,37590,37596,39749,39750,45974,45975};
	const int families[] = {3208,3203,3203,3204,3205,3209,3210,3218,3219};
	for (int i = 0; i < 9; ++i) {
		const auto *tome = NightcapAALearning::Find(scrolls[i]);
		assert(tome && tome->Expendable() && tome->family == families[i] && tome->ordinal == 1);
	}
	Client g;
	auto &book = g.m_inv.inst;
	book.item.ScriptFileID = 3751; book.item.Classes = 65535; book.item.Races = 2048; book.item.Click.Type = 1;
	g.wallet = 18; book.id = 98471;
	assert(g.TryLearnAAFromItem(23) && !g.writes);
	g.base_race = 2048; book.id = 98473;
	assert(g.TryLearnAAFromItem(23) && !g.writes && g.wallet == 18);
	for (int i = 1; i <= 3; ++i) {
		book.id = 98470 + i;
		assert(!NightcapAALearning::Find(book.id)->Expendable());
		const auto balance = g.wallet;
		g.wallet = 3 * i - 1; assert(g.TryLearnAAFromItem(23) && g.writes == i - 1);
		g.wallet = balance; assert(g.TryLearnAAFromItem(23) && g.writes == i && g.wallet == balance - 3 * i);
		assert(g.TryLearnAAFromItem(23) && g.writes == i);
	}
	return 0;
}
