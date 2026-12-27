/* Exercise the actual treasure implementation against a private MariaDB bootstrap.
 * Simulate ONLY engine events, the item cache and the separate loot delivery API. */
#define FMT_HEADER_ONLY
#include <fmt/format.h>
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <memory>
#include <sstream>
#include <stdexcept>
#include <string>
#include <map>
#include <set>
#include <vector>
#include "zone/treasure.h"
#include "common/visible_ornaments.h"
using uint32=uint32_t;
using uint64=uint64_t;
#define USE_NPC_RANGE2 400
#define LogError(...) std::cerr << fmt::format(__VA_ARGS__) << "\n"
namespace Chat { enum { White,Yellow,Red }; }
namespace Saylink { std::string Silent(std::string,std::string s){return s;} }
namespace Strings {
unsigned ToUnsignedInt(std::string s){return std::stoul(s);}
uint64 ToUnsignedBigInt(std::string s){return std::stoull(s);}
std::string ToLower(std::string s){for (auto &ch:s) ch=std::tolower(ch);return s;}
}
namespace glm {
struct vec3 {float x,y,z; vec3(float x,float y,float z):x(x),y(y),z(z){}};
struct vec4:vec3 {vec4(float x,float y,float z,float=0):vec3(x,y,z){}};
}
float DistanceSquared(glm::vec4 a,glm::vec4 b){return (a.x-b.x)*(a.x-b.x)+(a.y-b.y)*(a.y-b.y)+(a.z-b.z)*(a.z-b.z);}
struct Result {
	bool ok=true;
	unsigned affected=0;
	std::vector<std::string> values;
	struct Row { Result *r; const char *operator[](int i){return r->values.at(i).c_str();} };
	Row begin(){return {this};}
	bool Success(){return ok;}
	unsigned RowCount(){return !values.empty();}
	unsigned RowsAffected(){return affected;}
};
struct Data {
	uint32 ID=0,Slots=1,ItemType=0,AugType=0,ReqLevel=0,MaxCharges=0;
	bool NoRent=true;
	const char *Lore="Nightcap appearance ornament",*Name="Farcoin's find";
};
namespace EQ {struct ItemInstance { Data item; Data* GetItem(){return &item;} };}
struct Database {
	std::string fail;
	bool lose_commit=false;
	uint32 missing=0;
	Data cached;
	int *LoadNPCTypesData(uint32 id){static int type; type=id;return &type;}
	Data *GetItem(uint32 id){
		if (!id || missing==id) return nullptr;
		cached=Data{};cached.ID=id;
		if (id==1000001){cached.ItemType=54;cached.AugType=1u<<19;}
		else if (id>=186400 && id<800000) {
			cached.ItemType=54;cached.AugType=64;
			auto band=(id%200000-186400)/8;
			cached.ReqLevel=band==1?15:band==3?45:55;
		}
		return &cached;
	}
	EQ::ItemInstance *CreateItem(uint32 i,int){return new EQ::ItemInstance{*GetItem(i)};}
	Result QueryDatabase(std::string sql,bool retry=false) {
		assert(!retry);
		if (!fail.empty() && sql.find(fail)==0) {fail.clear();return {false};}
		std::cout<<sql<<std::endl;
		std::string line;
		if(!std::getline(std::cin,line)) std::abort();
		Result r;
		if(line=="ERR") r.ok=false;
		else if(line.rfind("N ",0)==0) r.affected=std::stoul(line.substr(2));
		else if(!line.empty()){
			std::stringstream ss(line);
			while(std::getline(ss,line,'\t')) r.values.push_back(line);
		}
		if (sql=="COMMIT" && lose_commit) {lose_commit=false; r.ok=false;}
		return r;
	}
} database,content_db;
struct Random {
	int site=0,prize=0,essence=1;
	int Int(int a,int b){
		if(a==100000) return 123456;
		if(a==1 && b==100) return essence;
		if(b==99) return prize;
		if(b==7) return site;
		return a;
	}
};
struct Terrain {float FindGround(glm::vec3 pt,void*){return pt.z-6.75f;}};
struct Zone {
	unsigned id=22,instance=0,version=0;
	Random random;
	Terrain ground,*zonemap=&ground;
	unsigned GetZoneID(){return id;}
	unsigned GetInstanceID(){return instance;}
	unsigned GetInstanceVersion(){return version;}
	bool HasMap(){return true;}
	bool CanDoCombat(){return true;}
} local,*zone=&local;
struct Client;
struct Mob {
	uint32 type=0;
	Client *client=nullptr;
	Mob *master=nullptr;
	NPC *npc=nullptr;
	glm::vec4 pos{0,0,0};
	std::map<std::string,std::string> vars;
	uint32 GetNPCTypeID(){return type;}
	bool IsNPC(){return npc!=nullptr;}
	bool IsClient(){return client!=nullptr;}
	bool HasOwner(){return master!=nullptr;}
	NPC* CastToNPC(){return npc;}
	Client* CastToClient(){return client;}
	Mob* GetUltimateOwner(){return master?master:this;}
	void SetEntityVariable(std::string k,std::string v){vars[k]=v;}
	std::string GetEntityVariable(std::string k){return vars[k];}
	glm::vec4 GetPosition(){return pos;}
	float GetX(){return pos.x;} float GetY(){return pos.y;} float GetZ(){return pos.z;}
};
enum class GravityBehavior{Water};
struct NPC:Mob {
	bool dead=false;
	uint32 swarm=0;
	NPC(int *id,void*,glm::vec4 p,GravityBehavior){npc=this;type=*id;pos=p;}
	uint32 GetSwarmOwner(){return swarm;}
	bool GetDepop(){return dead;}
	void Depop(){dead=true;}
	void AddToHateList(Client*,int,int,bool){}
};
struct Client:Mob {
	struct { int platinum=1000000; }m_pp;
	std::string m_treasure_confirm;
	uint64 m_treasure_deadline=0;
	uint32 m_treasure_tier=0,character=42;
	bool connected=true,combat=false,dead=false,los=true,lore=false;
	int level=60,era=1,room=100,items=0,updates=0;
	std::string last,popup;
	void SendPopupToClient(const char*,const char *page){popup=page;assert(popup.size()<4096);}
	struct Trade {bool With(){return false;}} *trade=nullptr;
	struct Inv {bool CursorEmpty(){return true;}} inv;
	Client(){client=this;}
	void TreasureMap(uint32,const std::string&);
	uint32 CharacterID(){return character;}
	int GetLevel(){return level;}
	bool Connected(){return connected;}
	bool ClientDataLoaded(){return connected;}
	bool IsDead(){return dead;}
	bool IsEngaged(){return combat;}
	bool IsZoning(){return false;} bool IsHoveringForRespawn(){return false;}
	bool AutoAttackEnabled(){return false;} bool IsCasting(){return false;} bool IsStunned(){return false;}
	bool IsMezzed(){return false;} bool IsFeared(){return false;} bool IsAIControlled(){return false;}
	bool GetTradeskillObject(){return false;} bool IsLooting(){return false;}
	int GetMerchantSessionEntityID(){return 0;}
	Inv& GetInv(){return inv;}
	bool CheckLosFN(Mob*){return los;} bool CheckLosFN(float,float,float,int){return los;}
	bool CheckLoreConflict(Data*){return lore;}
	void SendMoneyUpdate(){updates++;}
	void RecalcWeight(){}
	void QuarantineItemTransfer(const char*){connected=false;}
	void Message(int,const char *s,...){char buf[1024];va_list args;va_start(args,s);vsnprintf(buf,sizeof(buf),s,args);va_end(args);last=buf;}
};
struct Entities {
	Client *player=nullptr;
	std::map<unsigned,NPC*> all;
	Mob* GetMob(unsigned id){if(id==1)return player;return all.count(id)?all.at(id):nullptr;}
	Mob* GetMobByNpcTypeID(uint32 id){return all.at(71);}
	auto& GetNPCList(){return all;}
	Client* GetClientByCharID(uint32 id){return player->character==id ? player:nullptr;}
	void AddNPC(NPC *n,bool,bool){all[all.size()+72]=n;}
} entity_list;
namespace NightcapProgression {int EffectiveEra(Client *c){return c->era;}}
namespace NightcapHunt {uint32 TreasureOrnament(){return 1000001;}}
namespace NightcapLoot {
bool ValidDropID(const std::string &s){return s.size()==36;}
std::string NewDropID(){static unsigned n=0;return fmt::format("12345678-1234-1234-1234-{:012}",++n);}
enum class TransferResult { Delivered,Declined,Uncertain };
bool uncertain=false;
TransferResult ReceiveItem(Client *c,EQ::ItemInstance &i,std::vector<std::string> ids){
	if(!c->room)return TransferResult::Declined;
	auto r=database.QueryDatabase(fmt::format("INSERT INTO character_advloot_claims VALUES ('{}',{},{})",ids[0],c->character,i.item.ID));
	assert(r.Success());
	c->items++;c->room--;
	if(uncertain){uncertain=false;c->connected=false;return TransferResult::Uncertain;}
	return TransferResult::Delivered;
}
}
#include "zone/gilded_court.h"
#include "zone/treasure.inc"

int main(){
	using namespace NightcapTreasure;
	Client c,other;
	other.character=93;
	entity_list.player=&c;
	int id=Tessa;
	NPC t(&id,nullptr,{0,0,0},GravityBehavior::Water);
	entity_list.all[71]=&t;
	auto ask=[&](std::string s){c.TreasureMap(71,s);};
	auto cmd=[&](std::string s){c.TreasureMap(0,s);};
	auto buy=[&](std::string s){ask(s);cmd("confirm 123456");};
	auto balance=[&](){return std::stoi(database.QueryDatabase("SELECT platinum FROM character_currency WHERE id=42").begin()[0]);};
	auto sync=[&](){c.connected=true;c.m_pp.platinum=balance();};
	assert(Read(42).id.empty());
	for (unsigned tier=0;tier<3;++tier) {
		for (auto item:Equipment[tier]) { assert(Prize(tier,item)); }
		for (unsigned pos=0;pos<8;++pos) {
			for (unsigned roll=0;roll<100;++roll) {
				auto id=GemBase(tier)+pos+200000*Quality(tier,roll);
				assert(Prize(tier,id) && !Prize((tier+1)%3,id));
			}
		}
		assert(!Prize(tier,Essence) && !Prize(tier,600000+GemBase(tier)));
	}
	auto court=[&](){
		zone->id=GildedCourt::Hall;
		zone->instance=GildedCourt::Room;
		zone->version=GildedCourt::Version;
	};
	assert(!AtTessa(&c,71));
	zone->id=GildedCourt::Hall;
	assert(!AtTessa(&c,71));
	court();zone->instance++;assert(!AtTessa(&c,71));
	court();zone->version=0;assert(!AtTessa(&c,71));
	court();assert(AtTessa(&c,71));
	ask("hail");assert(c.last.find("closed")!=std::string::npos);
	database.QueryDatabase("UPDATE nightcap_treasure_config SET sales=1");
	c.era=0;buy("royal");c.level=24;buy("weathered");c.level=44;buy("gilded");
	c.level=60;c.era=1;c.pos.x=100;buy("gilded");c.pos.x=0;
	c.combat=true;buy("weathered");c.combat=false;
	c.los=false;buy("weathered");c.los=true;
	ask("royal");cmd("confirm 987654");c.m_treasure_deadline=0;cmd("confirm 123456");
	assert(Read(42).id.empty() && balance()==1000000);
	c.m_pp.platinum=1;buy("weathered");c.m_pp.platinum=999999;buy("gilded");
	assert(Read(42).id.empty() && balance()==1000000);
	sync();
	database.fail="INSERT INTO nightcap_treasure_maps";buy("gilded");
	assert(Read(42).id.empty() && balance()==1000000);
	database.missing=900000;buy("gilded");database.missing=0;
	assert(Read(42).id.empty() && balance()==1000000);
	int paid=0,delivered=0;
	for(unsigned index=0;index<24;++index) {
		auto tier=index/8;
		auto &s=Sites[index];
		c.pos={0,0,0};court();zone->random.site=index%8;
		zone->random.prize=index%3==0 ? 10 : index%3==1 ? 60 : 90;
		zone->random.essence=index%2==0 ? Tiers[tier].essence : Tiers[tier].essence+1;
		database.lose_commit=index==0;
		buy(Tiers[tier].name);
		if(index==0){assert(!c.connected);sync();}
		paid+=Tiers[tier].price;
		auto m=Read(42);
		assert(m.site==index && !m.won && !m.id.empty() && m.items[2]==(index%2==0?Essence:0));
		assert(c.m_pp.platinum==1000000-paid && balance()==c.m_pp.platinum);
		auto duplicate=database.QueryDatabase("INSERT IGNORE INTO nightcap_treasure_maps "
			"(map_id,character_id,tier,site,cost_pp,prize,material,essence,prize_id,material_id,essence_id) "
			"SELECT UUID(),character_id,tier,site,cost_pp,prize,material,essence,UUID(),UUID(),UUID() "
			"FROM nightcap_treasure_maps WHERE active_owner=42");
		assert(duplicate.Success() && duplicate.RowsAffected()==0);
		cmd("confirm 123456");buy("weathered");
		assert(balance()==1000000-paid && Read(42).id==m.id);
		assert(Read(93).id.empty());
		auto count=entity_list.all.size();
		cmd("claim");cmd("dig");assert(c.items==delivered && entity_list.all.size()==count);
		zone->id=s.zone_id;zone->instance=0;zone->version=0;c.pos={s.x,s.y,s.z+20};cmd("dig");
		c.pos.z=s.z;zone->instance=2;cmd("dig");zone->instance=0;zone->version=1;cmd("dig");zone->version=0;
		assert(entity_list.all.size()==count);
		c.pos.x+=500;cmd("map");assert(c.popup.find("<table>")!=std::string::npos && c.popup.find("/loc")==std::string::npos);
		c.pos.x=s.x;cmd("hint");assert(c.popup.find("/loc")!=std::string::npos);
		cmd("dig");cmd("dig");assert(entity_list.all.size()==count+1);
		auto guardian=entity_list.all.rbegin()->second;
		assert(Guardian(guardian) && Blocked(guardian,&other) && !Blocked(guardian,&c));
		Defeat(guardian,&other);assert(!Read(42).won);
		c.connected=false;Tick(guardian);assert(guardian->dead);c.connected=true;
		cmd("dig");guardian=entity_list.all.rbegin()->second;
		c.dead=true;Tick(guardian);assert(guardian->dead);c.dead=false;
		cmd("dig");guardian=entity_list.all.rbegin()->second;
		c.pos.x=s.x+121;Defeat(guardian,&c);Tick(guardian);assert(guardian->dead && !Read(42).won);c.pos.x=s.x;
		cmd("dig");guardian=entity_list.all.rbegin()->second;
		guardian->vars["treasure-end"]="0";Tick(guardian);assert(guardian->dead);
		cmd("dig");guardian=entity_list.all.rbegin()->second;
		Mob pet;pet.master=&c;
		assert(!Blocked(&pet,guardian));
		Defeat(guardian,index%2?&pet:&c);guardian->Depop();
		assert(Read(42).won);
		database.QueryDatabase("UPDATE nightcap_treasure_config SET sales=0");
		c.room=0;cmd("claim");assert(c.items==delivered);
		c.room=1;NightcapLoot::uncertain=index==0;cmd("claim");
		assert(c.items==delivered+1);sync();
		c.room=4;court();c.pos={0,0,0};
		if(index==1) database.fail="UPDATE nightcap_treasure_maps SET claimed_at";
		cmd("claim");cmd("claim");
		delivered+=index%2==0?3:2;
		assert(c.items==delivered && Read(42).id.empty());
		database.QueryDatabase("UPDATE nightcap_treasure_config SET sales=1");
	}
	assert(paid==320000 && delivered==60 && c.updates==23);
	std::cerr<<"PASS 24 maps, 320000 pp, 60 rewards, owner and pet victories, replay, failure and recovery\n";
}
