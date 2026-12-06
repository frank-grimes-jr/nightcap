#include "zone/bag_sort_storage.h"
#include <any>
#include <cassert>
#include <fstream>
#include <list>
#include <map>
#include <sstream>
using int16 = int;
using uint8 = unsigned char;
using uint32 = unsigned int;
using uint64 = unsigned long long;
namespace fmt {
inline std::string format(std::string text) { return text; }
template <typename T, typename... Rest>
std::string format(std::string text, const T &value, Rest... rest) {
	std::ostringstream out;
	out << value;
	text.replace(text.find("{}"), 2, out.str());
	return format(text, rest...);
}
}
namespace Deity { int GetBitmask(int value) { return value; } }
namespace NightcapItemXP { constexpr int PowerSourceMask=1; }
namespace Chat { enum { Yellow }; }
enum { ItemPacketTrade, ItemPacketLimbo, EVENT_EQUIP_ITEM, EVENT_UNEQUIP_ITEM, EVENT_EQUIP_ITEM_CLIENT, EVENT_UNEQUIP_ITEM_CLIENT };
enum { invWhereCursor=1, invWhereSharedBank=2, INVALID_INDEX=-1 };
#define LogInventory(...) (void)0
namespace EQ {
bool ValueWithin(int value, int first, int last) { return value>=first && value<=last; }
namespace invslot {
constexpr int slotPrimary=13, slotSecondary=14, slotPowerSource=21, GENERAL_BEGIN=23, GENERAL_END=32,
	slotCursor=33, EQUIPMENT_BEGIN=0, EQUIPMENT_END=22, SLOT_INVALID=-1;
}
namespace invbag { constexpr int CURSOR_BAG_BEGIN=331, CURSOR_BAG_END=340, GENERAL_BAGS_BEGIN=251, GENERAL_BAGS_END=330; }
namespace invaug { constexpr int SOCKET_COUNT=6; }
namespace item { enum { ItemTypeAugmentation=20, ItemTypeWindInstrument, ItemTypeStringedInstrument, ItemTypeBrassInstrument,
	ItemTypePercussionInstrument, ItemType2HSlash=1, ItemType2HBlunt=4, ItemType2HPiercing=35 }; }
struct ItemData {
	bool two=true, Attuneable=false;
	int Size=3, Deity=1, ReqLevel=1, BagSlots=2, BagSize=3, Slots=0;
	uint8 ItemType=1;
	int LoreGroup=0;
	uint32 ID=0;
	static bool CheckLoreConflict(const ItemData *a, const ItemData *b) {
		return a->LoreGroup!=0 && a->LoreGroup==b->LoreGroup && (a->LoreGroup!=-1 || a->ID==b->ID);
	}
	const char *Name="fixture";
	bool IsType2HWeapon() const { return two; }
};
struct ItemInstance {
	uint32 id, serial;
	ItemData data;
	bool primary=true, weapon=true, bag=false, attuned=false, stack=false;
	int required=1, evolving=0;
	ItemInstance *augment=nullptr;
	std::map<int, ItemInstance*> contents;
	auto *GetContents() { return &contents; }
	ItemInstance(uint32 i, uint32 guid) : id(i), serial(guid) {}
	const ItemData *GetItem() const { return &data; }
	bool IsClassCommon() const { return !bag; }
	bool IsClassBag() const { return bag; }
	bool IsWeapon() const { return weapon; }
	bool IsEquipable(int slot) const { return primary && slot==13; }
	bool IsSlotAllowed(int slot) const { return IsEquipable(slot); }
	int GetItemRequiredLevel(bool augments) const { assert(augments);return required; }
	uint32 GetID() const { return id; }
	uint32 GetSerialNumber() const { return serial; }
	int GetCharges() const { return -1; }
	int GetEvolveUniqueID() const { return evolving; }
	bool IsEvolving() const { return evolving!=0; }
	bool IsStackable() const { return stack; }
	void SetAttuned(bool value) { attuned=value; }
	bool IsAttuned() const { return attuned; }
	ItemInstance *GetAugment(int i) { return i==0 ? augment : nullptr; }
};
struct InventoryProfile {
	std::map<int,ItemInstance*> slots;
	std::list<ItemInstance*> queue;
	int HasItem(uint32,int,int) { return INVALID_INDEX; }
	int HasItemByLoreGroup(int,int) { return INVALID_INDEX; }
	uint64 PossessionsBitmask=~uint64(0);
	static int CalcSlotId(int slot) { return 23+(slot-251)/10; }
	static int CalcBagIdx(int slot) { return (slot-251)%10; }
	static int CalcMaterialFromSlot(int slot) { return slot; }
	static bool CanItemFitInContainer(const ItemData *i,const ItemData *b) { return i->Size<=b->BagSize; }
	InventoryProfile *GetLookup() { return this; }
	ItemInstance *GetItem(int slot) {
		if (slot==33) { return queue.empty() ? nullptr : queue.front(); }
		return slots[slot];
	}
	ItemInstance *operator[](int slot) { return GetItem(slot); }
	ItemInstance *PopItem(int slot) {
		auto *p=GetItem(slot);
		if (slot==33) { if (p) { queue.pop_front(); } }
		else { slots.erase(slot); }
		return p;
	}
	int PushItem(int slot,ItemInstance *item) {
		PopItem(slot);
		if (slot==33 && item) { queue.push_front(item); }
		else if (item) { slots[slot]=item; }
		return slot;
	}
	int CursorSize() { return int(queue.size()); }
	auto cursor_cbegin() { return queue.cbegin(); }
	auto cursor_cend() { return queue.cend(); }
};
}
struct Database {
	bool fail=false;
	std::string sql;
	bool Success() const { return !fail; }
	Database &QueryDatabase(const std::string &q,bool retry) { assert(!retry);sql=q;return *this; }
} database;
struct Parser {
	bool ItemHasQuestSub(EQ::ItemInstance*, int) { return true; }
	bool PlayerHasQuestSub(int) { return true; }
	int calls=0;
	template <typename... T> void EventItem(T...) { ++calls; }
	template <typename... T> void EventPlayer(T...) { ++calls; }
} parser;
Parser *parse=&parser;
struct Move { uint32 number_in_stack; };
struct Client {
	bool client_data_loaded=true, m_pet_armor_transfer_valid=true, earned=true, allowed=true;
	int level=50, refresh_count=0, timers=0;
	struct Trade { bool With() { return true; } };
	Trade *trade=nullptr;
	bool IsLooting() const { return false; }
	bool GetTraderID() const { return false; }
	bool GetCustomerID() const { return false; }
	bool GetEngagedWithParcelMerchant() const { return false; }
	bool GetTradeskillObject() const { return false; }
	EQ::InventoryProfile m_inv;
	EQ::InventoryProfile &GetInv() { return m_inv; }
	bool IsZoning() const { return false; } bool IsDead() const { return false; }
	bool IsTrader() const { return false; } bool IsBuyer() const { return false; }
	bool CanThisClassDualWield() const { return false; }
	bool HasBerserkerTwinGrip() const { return earned; }
	bool CanEquipItem(const EQ::ItemData*) const { return allowed; }
	int GetLevel() const { return level; }
	int GetDeity() const { return 1; }
	uint32 CharacterID() const { return 42; }
	void Message(int,const char*) {}
	void SetMaterial(int,uint32) {}
	void SendWearChange(int) {}
	void CalcBonuses() { ++refresh_count; }
	void ApplyWeaponsStance() {}
	void SetAttackTimer() { ++timers; }
	void SendItemPacket(int slot,EQ::ItemInstance *item,int packet) {
		assert(item && m_inv.GetItem(slot)==item && (slot!=33 || packet==ItemPacketLimbo));
	}
	void DeleteItemInInventory(int slot,int,bool,bool) { assert(!m_inv.GetItem(slot)); }
	void QuarantineItemTransfer(const char*) { m_pet_armor_transfer_valid=false; }
	bool CanUseTwinGripWeapon(const EQ::ItemInstance *inst) const;
	bool SwapTwinGripWeapons(int16 from,int16 to,bool promote);
	int16 FindLootEquipSlot(const EQ::ItemInstance &inst);
	bool drag(int16 src_slot_id,int16 dst_slot_id,uint32 count=0);
};
// PRODUCTION_METHODS
bool Client::drag(int16 src_slot_id,int16 dst_slot_id,uint32 count) {
	auto *src_inst=m_inv.GetItem(src_slot_id), *dst_inst=m_inv.GetItem(dst_slot_id);
	Move request{count};
	auto *move_in=&request;
	// HAND_VALIDATION
	return false;
}
int main() {
	std::ofstream output(R"(SQL_OUTPUT)");
	EQ::ItemInstance main(5504,101),second(5505,102),third(5506,103),next(5507,104),bag(6000,105),aug(7000,106);
	Client c;
	auto &slots=c.m_inv.slots;
	auto &queue=c.m_inv.queue;
	slots[13]=&main;
	queue={&second,&next};
	second.evolving=81;
	assert(c.FindLootEquipSlot(second)==14);
	second.data.Attuneable=true; second.augment=&aug; aug.data.Attuneable=true;
	assert(c.FindLootEquipSlot(second)==-1);
	for (bool *flag : {&c.earned,&c.allowed,&main.primary,&second.primary,&main.weapon,&second.weapon,&main.data.two}) {
		*flag=false; assert(!c.drag(33,14)); *flag=true;
	}
	second.required=51;assert(!c.drag(33,14));second.required=1;
	main.data.Deity=2;assert(!c.drag(33,14));main.data.Deity=1;
	assert(!c.drag(33,14,2) && !c.drag(14,33));
	Client::Trade trade;
	c.trade=&trade;assert(!c.drag(33,14));c.trade=nullptr;
	next.bag=true;next.contents[0]=&aug;
	assert(!c.drag(33,14) && queue.back()==&next);
	next.contents.clear();next.bag=false;
	second.data.LoreGroup=88;next.data.LoreGroup=88;
	assert(!c.drag(33,14));next.data.LoreGroup=0;
	main.data.LoreGroup=88;assert(!c.drag(33,14));main.data.LoreGroup=0;
	assert(!second.attuned && !aug.attuned && queue.size()==2 && database.sql.empty());
	assert(c.drag(33,14,1) && slots[14]==&second && slots[13]==&main);
	output << database.sql << '\n';
	assert(second.attuned && aug.attuned && queue.size()==1 && queue.front()==&next);
	assert(c.refresh_count==1 && c.timers==1 && parser.calls==2);
	queue={&third,&next};
	third.data.two=false;assert(!c.drag(33,14) && !c.drag(33,13));third.data.two=true;
	third.required=51;assert(!c.drag(14,33));third.required=1;
	assert(c.drag(33,14) && slots[14]==&third && queue.front()==&second && queue.back()==&next);
	output << database.sql << '\n';
	assert(c.drag(13,33) && slots[13]==&second && queue.front()==&main && queue.back()==&next);
	assert(c.drag(14,13) && slots[13]==&third && slots[14]==&second);
	assert(c.drag(13,14) && slots[13]==&second && slots[14]==&third);
	slots[23]=&bag;bag.bag=true;bag.data.BagSize=1;
	assert(!c.drag(14,251));bag.data.BagSize=3;
	assert(!c.drag(14,253) && !c.drag(14,261) && !c.drag(14,2000));
	assert(c.drag(14,251) && !slots[14] && slots[251]==&third);
	c.earned=false;assert(!c.drag(251,14));c.earned=true;
	assert(c.drag(251,14) && slots[14]==&third && !slots[251]);
	queue.clear();
	assert(c.drag(13,33) && slots[13]==&third && !slots[14] && queue.front()==&second);
	output << database.sql << '\n';
	assert(c.drag(33,14) && slots[14]==&second && queue.empty());
	c.earned=false;
	assert(c.drag(14,33) && queue.front()==&second && !slots[14]);
	c.earned=true;
	database.fail=true;
	assert(!c.drag(33,14) && !c.m_pet_armor_transfer_valid && queue.front()==&second && !slots[14]);
}
