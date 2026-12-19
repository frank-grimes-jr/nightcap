// Test the real command with deterministic inventory, timer, DB and packet doubles.
#define FMT_HEADER_ONLY
#include <fmt/format.h>
#include <cassert>
#include <cstdio>
#include <array>
#include <vector>
#include <map>
#include <set>
#include <iostream>
#include <cstring>
#include "common/reliquary.h"
#include "common/reliquary_protocol.h"
using uint32=uint32_t;
using uint64=uint64_t;
using uint8=uint8_t;
using int16=int16_t;
namespace Chat {enum {White,Yellow};}
namespace EQ {
namespace item {enum {ItemEffectEquipClick=4};}
namespace invslot {enum {GENERAL_BEGIN=23,GENERAL_END=32,slotCursor=33,BANK_BEGIN=2000,SHARED_BANK_BEGIN=2500};}
namespace invtype {enum {typeBank=1,typeSharedBank=2};}
struct ItemData {
	unsigned ID=0, Icon=100, BagSlots=0, RecastType=0, RecastDelay=0, CastTime=1000;
	int MaxCharges=-1;
	std::string Name="Cloak";
	struct { int Type=1,Effect=970,Level2=1; } Click;
	bool IsClassBag() const {return BagSlots>0;}
};
struct ItemInstance {
	ItemData d;
	int charges=-1,serial=129;
	const ItemData *GetItem()const{return &d;}
	int GetCharges()const{return charges;}
	uint32 GetID()const{return d.ID;}
	int GetSerialNumber()const{return serial;}
	bool IsClassBag()const{return d.IsClassBag();}
};
struct InventoryProfile {
	std::map<int,ItemInstance> bag;
	uint64_t PossessionsBitmask=~uint64_t(0);
	static int16 CalcSlotId(int16 parent,uint8 n){return 251+200*(parent-23)+n;}
	InventoryProfile *GetLookup(){return this;}
	ItemInstance *GetItem(int16 s){auto i=bag.find(s);return i==bag.end()?nullptr:&i->second;}
	bool SupportsClickCasting(int16){return true;}
	bool CursorEmpty(){return true;}
};
}
struct Result {
	struct Record {
		std::string v[2];
		struct Iter {
			Record *p;
			const char *operator[](size_t i) const{return p->v[i].c_str();}
			bool operator!=(Iter other)const{return p!=other.p;}
			Iter &operator++(){++p;return *this;}
		};
	};
	std::vector<Record> data;
	Record::Iter begin(){return {data.data()};}
	Record::Iter end(){return {data.data()+data.size()};}
	bool Success()const{return true;}
	int RowsAffected()const{return 1;}
};
struct Database {
	std::map<unsigned,EQ::ItemData> items;
	std::map<unsigned,unsigned> journal;
	bool down=false;
	EQ::ItemData *GetItem(unsigned id){return items.count(id)?&items.at(id):nullptr;}
	Result QueryDatabase(const std::string &sql,bool) {
		if(down)throw std::runtime_error("offline");
		Result result;
		if(sql.find("SELECT item_id,shortcuts")==0){
			for(auto [id,flags]:journal)result.data.push_back({{std::to_string(id),std::to_string(flags)}});
		}else if(sql.find("INSERT INTO")==0){
			for(auto &it:items){if(sql.find("(9,"+std::to_string(it.first)+")")!=std::string::npos)journal.emplace(it.first,0);}
		}else if(sql.find("SELECT COUNT")==0){
			result.data.push_back({{std::to_string(journal.size()),""}});
		}else if(sql.find("SELECT item_id,DATE")==0){
			for(auto [id,flags]:journal)result.data.push_back({{std::to_string(id),"2026-12-18"}});
		}else if(sql.find("UPDATE")==0){
			unsigned flags=0,id=0,prior=0;
			assert(std::sscanf(sql.c_str(),"UPDATE nightcap_relic_journal SET shortcuts=%u WHERE character_id=9 AND item_id=%u AND shortcuts=%u",&flags,&id,&prior)==3);
			assert(journal.at(id)==prior);journal[id]=flags;
		}else assert(false);
		return result;
	}
} database;
struct Spell {const char *name="Levitate";};
Spell records[1100], *spells=records;
bool IsValidSpell(int id){return id>0 && id<1100;}
struct Seperator {int argnum=7;const char *arg[8]{};};
struct ItemVerifyRequest_Struct {int slot=0,target=0;};
struct EQApplicationPacket {
	ItemVerifyRequest_Struct data;
	void *pBuffer=&data;
	EQApplicationPacket(int,int){}
};
enum {OP_ItemVerifyRequest, pTimerItemStart=100, pTimerUnlinkedItemStart=400};
constexpr uint32 RECAST_TYPE_UNLINKED_ITEM=~0u;
struct Client {
	EQ::InventoryProfile m_inv;
	std::set<int> titles;
	std::vector<std::string> frames;
	uint32 timer=0;
	bool client_data_loaded=true,m_pet_armor_transfer_valid=true;
	Client *trade=nullptr;
	int used=0;
	int With(){return 0;}
	Client *GetTarget(){return this;}
	Client &GetPTimers(){return *this;}
	uint32 remaining=72;
	uint32 GetRemainingTime(unsigned id){timer=id;return remaining;}
	int GetID(){return 17;}
	int GetLevel(){return 55;}
	int CharacterID(){return 9;}
	const char *GetName(){return "Rook";}
	bool Connected(){return true;}
	bool IsZoning(){return false;}
	bool IsDead(){return false;}
	bool IsTrader(){return false;}
	bool IsBuyer(){return false;}
	bool IsLooting(){return false;}
	bool IsAIControlled(){return false;}
	bool CheckTitle(int id){return titles.count(id);}
	void EnableTitle(int id){titles.insert(id);}
	std::string GetEntityVariable(const char *){return {};}
	void SetEntityVariable(const char *,const std::string &){}
	void Handle_OP_ItemVerifyRequest(EQApplicationPacket *p){assert(p->data.target==17);used=p->data.slot;}
	void Message(int,const char *,const char *prefix,const char *payload){frames.push_back(std::string(prefix)+payload);}
	void Message(int,const char *){}
	void ClickieRequest(const Seperator *);
	void run(unsigned view,unsigned page=0,unsigned action=0,unsigned idx=0,unsigned id=0,unsigned serial=0){
		Seperator sep;
		std::string tokens[8];
		unsigned i=1;
		for(auto value:{100u,view,page,action,idx,id,serial}){
			tokens[i]=std::to_string(value);sep.arg[i]=tokens[i].c_str();++i;
		}
		frames.clear();used=0;ClickieRequest(&sep);
	}
};
namespace NightcapProgression {int era=0; int EffectiveEra(Client *){return era;}}
#include "zone/reliquary.inc"

int main(){
	using namespace NightcapRelics;
	struct Location { int Type,Slot,SubIndex; };
	struct Pair { Location from_slot,to_slot; };
	struct Packet { uint32 count; Pair moves[2]; };
	EQ::InventoryProfile inventory;
	inventory.bag[23].d.ID=BagID;
	inventory.bag[2002].d.ID=BagID;
	inventory.bag[2501].d.ID=BagID;
	int16 from=0,to=0;
	Packet packet{1,{{{0,33,-1},{0,23,0}},{{0,23,3},{0,33,0}}}};
	auto blocked=[&](){return BlockBagExchange(packet,inventory,from,to);};
	assert(!blocked());
	packet.moves[0].from_slot.SubIndex=0;
	assert(blocked() && to==23);
	packet.moves[0].to_slot.Slot=24;
	assert(!blocked());
	packet.count=2;
	assert(blocked() && from==23);
	packet.moves[1].from_slot={1,2,0}; assert(blocked() && from==2002);
	packet.moves[1].from_slot={2,1,0}; assert(blocked() && from==2501);
	packet.moves[1].from_slot={0,24,0}; assert(!blocked());
	inventory.bag[33].d.ID=BagID; assert(blocked() && from==33);
	Client c;
	c.run(All);assert(c.frames.at(0).find("Buy Packwell")!=std::string::npos);
	auto &bag=c.m_inv.bag;bag[23].d.ID=BagID;bag[23].d.BagSlots=40;
	for(int i=0;i<40;++i){
		auto &d=bag[251+i].d;d.ID=i<6?Trail[i].id:unsigned(1000+i);database.items[d.ID]=d;
	}
	bag[291].d.ID=1;
	c.run(All,6);
	assert(database.journal.size()==40&&c.titles.size()==7&&c.titles.count(108)&&!c.titles.count(109));
	Page pg;
	for(const auto &f:c.frames)assert(pg.Accept(f,100,17,"Rook",All));
	assert(pg.complete && pg.occupied==40 && pg.pages==7 && pg.rows.back().index==40);
	c.run(Hunts);assert(c.frames.at(4).find("Kunark locked")!=std::string::npos);
	NightcapProgression::era=1;
	c.run(Hunts);assert(c.titles.count(109)&&c.frames.at(4).find("Found")!=std::string::npos);
	c.run(All,6,Star,40,1039,129);assert(database.journal.at(1039)==1);
	c.run(All,6,PinTravel,40,1039,129);assert(database.journal.at(1039)==3);
	c.run(Travel);assert(c.frames.size()==3);
	c.run(Travel,0,Activate,40,1039,128);assert(!c.used);
	c.run(Travel,0,Activate,40,1038,129);assert(!c.used);
	c.run(Travel,0,Activate,41,1,129);assert(!c.used);
	c.run(Travel,0,Activate,40,1039,129);assert(c.used==290);
	bag[290].d.Click.Type=4;
	c.run(All,0,Activate,40,1039,129);assert(!c.used);
	bag[290].d.Click.Type=1;bag[290].charges=0;
	c.run(All,0,Activate,40,1039,129);assert(!c.used);
	bag[290].charges=1;
	c.run(Stars);assert(c.frames.at(1).find("Unlimited")!=std::string::npos);
	bag[290].d.MaxCharges=3;bag[290].charges=3;
	c.run(Stars);assert(c.frames.at(1).find("3 left")!=std::string::npos);
	bag[290].d.RecastDelay=80;bag[290].d.RecastType=7;
	c.run(Stars);assert(c.timer==107&&c.frames.at(1).find("|72|")!=std::string::npos);
	bag[290].d.RecastType=RECAST_TYPE_UNLINKED_ITEM;
	c.run(Stars);assert(c.timer==1439);
	c.remaining=UINT32_MAX;c.run(Stars);assert(c.frames.at(1).find("4294967295")==std::string::npos);
	bag.erase(290);c.run(Stars);assert(c.frames.size()==2);
	c.run(Journal);assert(database.journal.size()==40);
	database.down=true;c.run(All);assert(c.frames.at(0).find("unavailable")!=std::string::npos);
	std::cout<<"Server journal, rewards, hunts, timer families, duplicate, stale and slot 40 tests passed\n";
}
