#define FMT_HEADER_ONLY
#include <fmt/format.h>
#include "zone/satchel_sale_storage.h"
#include "common/item_trade_policy.h"
#include "common/zone_hunt_catalog.h"
#include <cassert>
#include <iostream>
#include <map>
#include <unordered_set>
#include <array>
using uint64=uint64_t; using uint32=uint32_t; using int16=int16_t; using uint8=uint8_t;
namespace EQ {
namespace item { enum { ItemTypeFood=14, ItemTypeDrink=15 }; }
namespace invbag { constexpr int SLOT_COUNT=200; }
namespace invslot { constexpr int GENERAL_BEGIN=23, GENERAL_END=32; }
struct ItemData {
	uint32 ID=100, Price=100, FixedSellPrice=0;
	int ItemType=0, BagSlots=200;
	bool NoDrop=true, NoRent=true, bag=false;
	bool IsClassBag() const { return bag; }
};
struct ItemInstance {
	ItemData item;
	int charges=3, serial=81, aug=0;
	bool stack=true, charged=false, evolving=false;
	std::string custom;
	const ItemData* GetItem() const { return &item; }
	bool IsClassBag() const { return item.bag; }
	bool IsEvolving() const { return evolving; }
	uint64 GetEvolveUniqueID() const { return 0; }
	uint32 GetID() const { return item.ID; }
	int GetSerialNumber() const { return serial; }
	int GetColor() const { return 0; }
	bool IsStackable() const { return stack; }
	bool IsCharged() const { return charged; }
	int GetCharges() const { return charges; }
	bool IsAugmented() { return aug!=0; }
	int GetAugmentItemID(int i) const { return i==0 ? aug : 0; }
	bool IsAttuned() const { return false; }
	int GetOrnamentationIcon() const { return 0; }
	int GetOrnamentationIDFile() const { return 0; }
	int GetOrnamentHeroModel() const { return 0; }
	std::string GetCustomDataString() const { return custom; }
};
struct InventoryProfile { static int16 CalcSlotId(int i,int j) { return 4010+(i-23)*200+j; } };
}
struct Inventory {
	std::map<int,EQ::ItemInstance*> items;
	struct Lookup { uint64 PossessionsBitmask=~uint64{0}; } lookup;
	EQ::ItemInstance* GetItem(int16 slot) { auto it=items.find(slot); return it==items.end()?nullptr:it->second; }
	Lookup* GetLookup() { return &lookup; }
	bool CursorEmpty() { return !GetItem(33); }
};
namespace Chat { enum { White,Yellow }; }
namespace Class { enum { Merchant }; }
struct Vendor {
	bool IsNPC() const { return true; }
	int GetClass() const { return Class::Merchant; }
	int GetPosition() const { return 0; }
} vendor;
struct Entities { Vendor *GetMob(int id) { return id?&vendor:nullptr; } } entity_list;
constexpr int USE_NPC_RANGE2=100;
int DistanceSquared(int a,int b) { return (a-b)*(a-b); }
struct Zone { struct Random { unsigned Int(int,int) { return 100; } } random; } fake_zone,*zone=&fake_zone;
struct Db {
	int writes=0;
	bool ok=true;
	std::string sql;
	bool Success() { return ok; }
	Db& QueryDatabase(const std::string &s,bool retry) { assert(!retry); ++writes; sql=s; return *this; }
} database;
struct Seperator { int argnum=0; } sep;
struct Client {
	Inventory m_inv;
	NightcapSale::Review m_satchel_review;
	int merchant=1, distance=1, popups=0, updates=0;
	uint32 yes=0,no=0;
	bool client_data_loaded=true,m_pet_armor_transfer_valid=true,quarantine=false;
	std::string popup;
	struct Wallet { int platinum=10,gold=2,silver=3,copper=4; } m_pp;
	struct Trade { bool With() { return false; } } *trade=nullptr;
	uint32 CharacterID() { return 7; }
	uint32 GetMerchantSessionEntityID() { return merchant; }
	int GetPosition() { return distance; }
	bool IsZoning() { return false; }
	bool IsDead() { return false; }
	bool IsLooting() { return false; }
	bool IsTrader() { return false; }
	bool IsBuyer() { return false; }
	void SendFullPopup(const char*,const char*text,uint32 ok,uint32 cancel,int buttons,int duration,const char* a,const char* b) {
		assert(buttons==1 && duration==30 && std::string(a)=="Sell" && std::string(b)=="Cancel");
		popup=text; ++popups; yes=ok; no=cancel;
	}
	void QuarantineItemTransfer(const char*) { quarantine=true; }
	void SendMoneyUpdate() { ++updates; }
	void CalcBonuses() {}
	void RecalcWeight() {}
	void DeleteItemInInventory(int16 slot,int quantity,bool send,bool save) {
		assert(send && !save && !quantity); m_inv.items.erase(slot);
	}
	void Message(int,const char*,...) {}
	void ReviewSatchelSale(uint32 response=0);
};
struct Spell { int component[4]={-1,-1,-1,-1}; int no_expend_reagent[4]={-1,-1,-1,-1}; };
Spell records[4]; const Spell* spells=records; int SPDAT_RECORDS=4;
double rate=2.5;
#define RuleR(category,name) rate
// COMMAND_BODY
int main(int argc,char**) {
	records[0].component[0]=13073; records[1].component[3]=200; records[2].no_expend_reagent[0]=300;
	auto quote=[](EQ::ItemInstance copy) { uint32 units=0; return SellAllSlot(copy,units,SaleReagents()); };
	EQ::ItemInstance loot;
	assert(quote(loot)==750);
	for (int id : {13073,200,300,940024}) {
		auto reagent=loot; reagent.item.ID=id; assert(!quote(reagent));
		reagent.item.FixedSellPrice=1000; assert(!quote(reagent));
	}
	for (int type : {14,15}) {
		auto supply=loot; supply.item.ItemType=type; assert(!quote(supply));
		supply.item.FixedSellPrice=1000; assert(!quote(supply));
	}
	for (int n : {-1,0}) { auto empty=loot; empty.charges=n; assert(!quote(empty)); }
	auto temp=loot; temp.item.NoRent=false; assert(!quote(temp));
	temp.item.FixedSellPrice=1000; assert(quote(temp)==3000);
	temp.item.NoDrop=false; assert(!quote(temp));
	temp=loot; temp.item.Price=0; assert(!quote(temp));
	temp=loot; temp.evolving=true; assert(!quote(temp));
	temp=loot; temp.item.Price=1; assert(quote(temp)==8);
	spells=nullptr; assert(!quote(loot)); spells=records;
	SPDAT_RECORDS=0; assert(!quote(loot)); SPDAT_RECORDS=4;
	records[3].component[1]=100; assert(!quote(loot)); records[3].component[1]=-1;
	records[3].no_expend_reagent[0]=1; temp=loot; temp.item.ID=1; assert(quote(temp)==750);

	EQ::ItemInstance bag,other,charged,food;
	bag.item.ID=NightcapSale::BagID; bag.serial=80; bag.item.bag=true; bag.charges=0; bag.stack=false;
	other=bag; other.item.ID=60959;
	charged.item.ID=101; charged.stack=false; charged.charged=true; charged.charges=5;
	charged.item.FixedSellPrice=1000; charged.aug=555; charged.serial=82;
	food.item.ID=102; food.item.ItemType=14; food.charges=1; food.serial=83;
	Client c;
	auto &inv=c.m_inv.items;
	auto review=[&] { command_sell_all(&c,&sep); };
	auto yes=[&] { c.ReviewSatchelSale(c.yes); };
	inv={{1,&loot},{24,&other},{25,&loot},{4210,&loot},{2000,&bag},{9410,&loot}};
	review(); assert(!c.popups && !database.writes);
	inv[23]=&bag; inv[4012]=&food; review(); assert(!c.popups);
	inv[4010]=&loot; inv[4011]=&charged; inv[4211]=&loot;
	c.merchant=0; review(); c.merchant=1;
	inv[33]=&loot; review(); inv.erase(33);
	inv[26]=&bag; review(); inv.erase(26);
	c.m_inv.lookup.PossessionsBitmask=0; review(); c.m_inv.lookup.PossessionsBitmask=~uint64{0};
	sep.argnum=1; review(); sep.argnum=0;
	assert(!c.popups && !database.writes);
	review(); assert(c.popups==1 && c.yes!=c.no && NightcapSale::IsResponse(c.no));
	assert(c.popup.find("4 items")!=std::string::npos && c.popup.find("Slots kept: 1")!=std::string::npos);
	assert(c.popup.find("1 platinum, 7 gold, 5 silver, 0 copper")!=std::string::npos);
	assert(c.popup.find("augments")!=std::string::npos);
	c.ReviewSatchelSale(c.no); yes();
	review(); c.m_satchel_review.expires=NightcapSale::Clock::now(); yes();
	review(); const auto old=c.yes; review(); c.ReviewSatchelSale(old); c.ReviewSatchelSale(c.no);
	review(); ++loot.serial; yes(); --loot.serial; yes();
	review(); loot.custom="x' OR 1"; yes(); loot.custom.clear();
	review(); ++bag.serial; yes(); --bag.serial;
	review(); ++charged.aug; yes(); --charged.aug;
	review(); ++loot.charges; yes(); --loot.charges;
	review(); ++loot.item.ID; yes(); --loot.item.ID;
	review(); rate=1; yes(); rate=2.5;
	review(); records[3].component[1]=100; yes(); records[3].component[1]=-1;
	review(); inv.erase(4012); yes(); inv[4012]=&food;
	review(); c.merchant=2; yes(); c.merchant=1;
	review(); c.distance=100; yes(); c.distance=1;
	review(); c.m_pp.platinum=INT32_MAX; yes(); c.m_pp.platinum=10;
	assert(!database.writes && !c.updates && inv.count(4010));
	database.ok=false; review(); yes(); assert(c.quarantine && inv.count(4010) && !c.updates);
	c.quarantine=false; database.ok=true; review(); yes(); yes();
	assert(database.writes==2 && c.updates==1 && !c.quarantine);
	assert(!inv.count(4010) && !inv.count(4011) && inv.count(4012) && inv.count(23));
	assert(inv.count(1) && inv.count(25) && inv.count(4210) && inv.count(9410) && inv.count(4211));
	assert(c.m_pp.platinum==11 && c.m_pp.gold==9 && c.m_pp.silver==8 && c.m_pp.copper==4);
	const auto small_sql = database.sql;
	Client full;
	full.m_inv.items[23]=&bag;
	full.m_inv.items[24]=&other;
	full.m_inv.items[4210]=&loot;
	std::array<EQ::ItemInstance,200> junk;
	for (int i=0; i<200; ++i) {
		junk[i].serial=200+i;
		full.m_inv.items[4010+i]=&junk[i];
	}
	full.ReviewSatchelSale();
	assert(full.popup.find("600 items")!=std::string::npos && full.popup.find("150 platinum")!=std::string::npos);
	++junk.back().serial;
	full.ReviewSatchelSale(full.yes);
	assert(database.writes==2 && full.m_inv.items.size()==203);
	--junk.back().serial;
	full.ReviewSatchelSale(); full.ReviewSatchelSale(full.yes);
	assert(full.m_inv.items.size()==3 && full.m_inv.GetItem(4210)==&loot && full.m_pp.platinum==160);
	assert(!full.m_inv.GetItem(4209) && database.writes==3);
	if (argc>1) { std::cout << (argc==2 ? small_sql : database.sql); }
	else { std::cout << "Sale Satchel native review, cancellation, price, protection and mutation checks passed.\n"; }
}
