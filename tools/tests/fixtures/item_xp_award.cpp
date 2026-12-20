// Boundary doubles for the extracted production award method. SQL arithmetic,
// metadata parsing, family checks and native row snapshots are production code.
#include "common/item_xp_eligibility.h"
#include "common/item_xp_metadata.h"
#include "common/item_xp_inventory.h"
#include "common/item_xp_aa.h"
#include "common/consume_item.h"
#include "zone/raid_augment_custody.h"
#include "common/paladin_weapon_grip.h"
#include "common/advanced_loot_policy.h"
#include <array>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include <map>
#include <stdexcept>
#include <vector>
using uint8=uint8_t;using uint32=uint32_t;using int16=int16_t;
#define CHECK(x) do { if (!(x)) { std::fprintf(stderr,"line %d: %s\n",__LINE__,#x); std::exit(1); } } while(false)
bool enabled=true;
#define RuleB(category,rule) enabled
#define RuleI(category,rule) points_per_level
int points_per_level=20;
constexpr int INVALID_INDEX=-1,invWhereWorn=1,invWhereSharedBank=8,ItemPacketTrade=1,ItemPacketLimbo=2;
namespace Chat {enum {Yellow,Green,Red};}
namespace Strings {
std::vector<std::string> Split(const std::string& s,const std::string& delimiter) {
 std::vector<std::string> out;size_t start=0,end;
 while((end=s.find(delimiter,start))!=std::string::npos){out.push_back(s.substr(start,end-start));start=end+delimiter.size();}
 out.push_back(s.substr(start));return out;
}
}
namespace EQ {
namespace item {enum {ItemTypeAugmentation=54};}
namespace versions {enum class ClientVersion {RoF,RoF2};}
namespace invslot {constexpr int16 slotPowerSource=21,slotCursor=33,EQUIPMENT_BEGIN=0,EQUIPMENT_END=22;}
namespace invbag {constexpr int16 CURSOR_BAG_BEGIN=400,CURSOR_BAG_END=409,CURSOR_BAG_COUNT=10,SLOT_COUNT=10;}
namespace invaug {constexpr uint8 SOCKET_COUNT=6;}
struct ItemData {
 uint32 ID=1001,Slots=4,AugType=0,Color=7,AugRestrict=0;int LoreGroup=0;
 uint8 ItemClass=0,NoRent=255,ReqLevel=1,RecLevel=1,ItemType=0,BagSlots=0;
 bool Stackable=false;std::string Name="Cloth Cap";
 std::array<unsigned,6> AugSlotType{1,1,1,1,1,1};
};
struct ItemInstance {
 ItemData definition;uint32 color=7;int charges=-1;bool bound=true,evolving=false,scaling=false;
 std::map<std::string,std::string> m_custom_data;std::array<ItemInstance*,6> aug{};
 const ItemData* GetItem()const{return &definition;}uint32 GetID()const{return definition.ID;}
 bool IsEvolving()const{return evolving;}uint32 GetEvolveUniqueID()const{return 0;}
 bool IsScaling()const{return scaling;}bool IsStackable()const{return definition.Stackable;}
 bool IsClassCommon()const{return true;}bool IsClassBag()const{return false;}
 const ItemInstance* GetItem(uint8)const{return nullptr;}
 ItemInstance* GetAugment(uint8 i)const{return aug[i];}
 uint32 GetAugmentItemID(uint8 i)const{return aug[i]?aug[i]->GetID():0;}
 uint32 GetColor()const{return color;}void SetColor(uint32 value){color=value;}
 uint32 GetSerialNumber()const{return 42;}int GetCharges()const{return charges;}
 bool ornamented=true;
 bool IsAttuned()const{return bound;}void SetAttuned(bool value){bound=value;}
 uint32 GetOrnamentationIcon()const{return ornamented?72:0;}
 uint32 GetOrnamentationIDFile()const{return ornamented?73:0;}int GetOrnamentHeroModel()const{return ornamented?-7:0;}
 std::string GetCustomDataString()const;
 void SetCustomDataString(const std::string&);
 void SetCustomData(const std::string&,const std::string&);
 void DeleteCustomData(const std::string&);
 void RefreshPaladinWeaponGrip(){} // separately covered by actual grip/Restore tests
};
}
struct InventoryRow {
 uint32 character_id=0,slot_id=0,item_id=0,charges=0,color=0;
 uint32 augment_one=0,augment_two=0,augment_three=0,augment_four=0,augment_five=0,augment_six=0,instnodrop=0;
 std::string custom_data;uint32 ornament_icon=0,ornament_idfile=0;int ornament_hero_model=0;uint32 guid=0;
};
struct Reply {
 bool ok=true;int affected=1;std::vector<std::string> row{"1"};std::vector<const char*> pointers;
 bool Success()const{return ok;}size_t RowCount()const{return 1;}int RowsAffected()const{return affected;}
 const char** begin(){pointers.clear();for(auto& field:row)pointers.push_back(field.c_str());return pointers.data();}
};
struct Database {
 std::map<uint32,EQ::ItemData> items;int failure=0,queries=0,updates=0;bool committed=false,paid=false;
 EQ::ItemInstance *observed=nullptr;uint32 expected_id=0;std::string expected_data,sql;
 const EQ::ItemData* GetItem(uint32 id){auto it=items.find(id);return it==items.end()?nullptr:&it->second;}
 Reply QueryDatabase(const std::string& query,bool retry){
  CHECK(!retry);++queries;Reply r;
  if(query.find("UPDATE ")==0 || query.find("BEGIN NOT ATOMIC")==0){
   CHECK(observed&&observed->GetID()==expected_id&&observed->GetCustomDataString()==expected_data);
   ++updates;sql=query;committed=true;
   if(paid){CHECK(query.find("JOIN character_data")!=std::string::npos);r.affected=2;}
   if(failure==6){r.ok=false;return r;}
   if(failure==7){r.affected=0;committed=false;return r;}
   if(failure==8)throw std::runtime_error("lost acknowledgement");
   if(failure==9){r.affected=paid?1:2;return r;}
   return r;
  }
  if(query.find("TABLES")!=std::string::npos){r.row={paid?"2":"1"};r.ok=failure!=1;if(failure==2)r.row={"0"};}
  if(query.find("TRIGGERS")!=std::string::npos)r.row={failure==3?"1":"0"};
  if(query.find("@@in_transaction")!=std::string::npos)r.row={failure==4?"1":"0",failure==5?"0":"1"};
  return r;
 }
} database;
struct Inventory {
 std::map<int16,EQ::ItemInstance> slots;bool fail_put=false,other_lore=false;int puts=0;
 std::vector<EQ::ItemInstance*> cursor;
 auto cursor_cbegin()const{return cursor.cbegin();}auto cursor_cend()const{return cursor.cend();}
 EQ::ItemInstance* GetItem(int16 slot){if(slot==33)return cursor.empty()?nullptr:cursor.front();auto it=slots.find(slot);return it==slots.end()?nullptr:&it->second;}
 int16 PutItem(int16 slot,const EQ::ItemInstance& item){CHECK(database.committed);++puts;if(fail_put)return -1;slots[slot]=item;return slot;}
 int HasItemByLoreGroup(int,uint8){return other_lore?23:INVALID_INDEX;}
};
struct Client {
 Inventory inventory;bool connected=true,loaded=true,dead=false,lore=false,pet_lore=false,bad_augment=false,packet_failure=false;
 EQ::versions::ClientVersion ClientVersion()const{return EQ::versions::ClientVersion::RoF2;}
 uint8 level=10;int quarantines=0,packets=0,bonuses=0,messages=0;
 struct PP {uint32 aapoints=3,aapoints_spent=10,expAA=123,exp=456;} pp;
 struct EPP {uint32 expended_aa=2;} epp;
 bool valid_aa=true,unconscious=false,casting=false;int saves=0,aa_packets=0;
 PP& GetPP(){return pp;} EPP& GetEPP(){return epp;}
 int GetAAPoints(){return pp.aapoints;} bool HasValidEarnedAAState(){return valid_aa;}
 void SendAlternateAdvancementStats(){CHECK(database.committed);++aa_packets;}
 void SendAlternateAdvancementPoints(){CHECK(database.committed);++aa_packets;}
 bool IsUnconscious(){return unconscious;} bool IsCasting(){return casting;}
 bool IsZoning(){return false;}bool IsAIControlled(){return false;}
 bool IsLooting(){return false;}bool GetMerchantSessionEntityID(){return false;}bool GetTradeskillObject(){return false;}
 struct Trade {bool With(){return false;}};Trade* trade=nullptr;
 void DeleteItemInInventory(int16 slot,int quantity,bool send,bool save){
  CHECK(database.committed&&slot==33&&!quantity&&send&&!save&&!inventory.cursor.empty());
  inventory.cursor.erase(inventory.cursor.begin());
 }
 uint32 GetEXPForLevel(int l){return static_cast<uint32>((l-1)*1000);}
 bool Connected(){return connected;}bool ClientDataLoaded(){return loaded;}bool IsDead(){return dead;}
 uint8 GetLevel(){return level;}uint32 CharacterID(){return 7;}Inventory& GetInv(){return inventory;}
 bool CheckLoreConflict(const EQ::ItemData* item){
  return lore || (NightcapRaidAug::IsReward(item->ID) && NightcapRaidAug::IncomingTrophies::OnCursor(inventory,item->ID));
 }bool PetArmorLoreConflict(const EQ::ItemData*){return pet_lore;}
 bool IsAugmentRestricted(uint8,uint32){return bad_augment;}
 void QuarantineItemTransfer(const char*){++quarantines;connected=loaded=false;}
 void SendItemPacket(int16,const EQ::ItemInstance*,int){CHECK(database.committed);++packets;if(packet_failure)throw std::runtime_error("packet");}
 void CalcBonuses(){++bonuses;}
 template<class... T>void Message(T...){++messages;}
};

// NATIVE_METADATA
namespace NightcapLoot {
// NATIVE_AWARD
}

Client seed() {
 enabled=true;database=Database{};
 const char* names[]={"Cloth Cap","Cloth Cap (Polished)","Cloth Cap (Exalted)","Cloth Cap (Ascended)"};
 for(uint32 i=0;i<4;++i){EQ::ItemData d;d.ID=1001+i*200000;d.Name=names[i];d.Color=7+i;database.items[d.ID]=d;}
 Client c;c.inventory.slots[21]=EQ::ItemInstance{};return c;
}
void prepare(Client& c) {
 database.observed=c.inventory.GetItem(21);database.expected_id=database.observed?database.observed->GetID():0;
 database.expected_data=database.observed?database.observed->GetCustomDataString():"";database.committed=false;
}
void near_upgrade(Client& c){auto* item=c.inventory.GetItem(21);item->SetCustomData(NightcapItemXP::Key,"1:1001:79999999");}
int main() {
 using namespace NightcapLoot;
 using NightcapItemXP::ReadMetadata;
 // All trophy families use real tier IDs and the same durable award path.
 for(uint32 base=963200;base<=963228;++base){
  if(base>=963216&&base<=963219)continue;
  auto c=seed();
  const char* suffix[]={""," (Polished)"," (Exalted)"," (Ascended)"};
  const uint8 level=base<963220?50:base<963223?55:60;
  for(uint32 t=0;t<4;++t){
   EQ::ItemData d;d.ID=base+32*t;d.Name=std::to_string(base)+suffix[t];d.LoreGroup=-1;
   d.Slots=1u<<17;d.AugType=1u<<21;d.ItemType=54;d.ReqLevel=d.RecLevel=level;
   database.items[d.ID]=d;
  }
  auto* item=c.inventory.GetItem(21);item->definition=database.items[base];
  c.level=level-1;CHECK(!CanTrainItem(&c,item));c.level=level;
  auto& top=database.items[base+96];const auto good=top;
  top.Name="Wrong family";CHECK(!CanTrainItem(&c,item));top=good;
  top.ReqLevel=1;CHECK(!CanTrainItem(&c,item));top=good;
  top.LoreGroup=0;CHECK(!CanTrainItem(&c,item));top=good;
  CHECK(CanTrainItem(&c,item));
  c.lore=true;prepare(c);CHECK(AwardItemExperience(&c,1000000000)==TransferResult::Declined);
  CHECK(!database.updates&&item->GetID()==base);c.lore=false;
  EQ::ItemInstance donor;donor.definition=good;donor.ornamented=false;
  EQ::ItemInstance filler;
  c.inventory.cursor={&filler,&donor};prepare(c);
  CHECK(AwardItemExperience(&c,1000000000)==TransferResult::Declined);
  database.paid=true;CHECK(ApplyItemExperience(&c,1000000000,3)==TransferResult::Declined);
  CHECK(c.pp.aapoints==3&&!database.updates&&item->GetID()==base);
  database.paid=false;c.inventory.cursor.clear();
  c.inventory.cursor.push_back(&donor);CHECK(ConsumeTrainingCopy(&c)==TransferResult::Declined);
  CHECK(!database.updates&&c.inventory.cursor.size()==1);c.inventory.cursor.clear();
  for(uint32 t=1;t<=3;++t){
   prepare(c);
   CHECK(AwardItemExperience(&c,t*10*1365*level*level)==TransferResult::Delivered);
   CHECK(c.inventory.GetItem(21)->GetID()==base+32*t);
  }
  prepare(c);CHECK(AwardItemExperience(&c,1000000000)==TransferResult::Declined);
  CHECK(database.updates==3);
 }
 {auto c=seed();for(unsigned n=0;n<60;++n){prepare(c);const auto result=AwardItemExperience(&c,136500);
  if(result!=TransferResult::Delivered)std::fprintf(stderr,"award=%u result=%d id=%u queries=%d updates=%d metadata=%s\n",n,int(result),c.inventory.GetItem(21)->GetID(),database.queries,database.updates,c.inventory.GetItem(21)->GetCustomDataString().c_str());
  CHECK(result==TransferResult::Delivered);}
  CHECK(c.inventory.GetItem(21)->GetID()==601001&&c.inventory.GetItem(21)->GetCustomDataString().empty());
  // Every award here crosses a whole percent, which the item name shows.
  CHECK(c.packets==60&&c.bonuses==3&&database.updates==60);
  prepare(c);CHECK(AwardItemExperience(&c,136500)==TransferResult::Declined&&database.updates==60);}
 for(int failure=1;failure<=9;++failure){auto c=seed();prepare(c);database.failure=failure;
  const auto result=AwardItemExperience(&c,136500);
  CHECK(result==(failure<6?TransferResult::Declined:TransferResult::Uncertain));
  CHECK(c.inventory.GetItem(21)->GetCustomDataString().empty()&&!c.packets&&!c.inventory.puts);
  CHECK(c.quarantines==(failure<6?0:1));CHECK(database.updates==(failure<6?0:1));}
 {auto c=seed();prepare(c);c.inventory.fail_put=true;CHECK(AwardItemExperience(&c,136500)==TransferResult::Uncertain);
  CHECK(database.committed&&c.quarantines==1&&!c.loaded);}
 {auto c=seed();near_upgrade(c);prepare(c);c.packet_failure=true;CHECK(AwardItemExperience(&c,1)==TransferResult::Uncertain);
  CHECK(database.committed&&c.quarantines==1&&c.inventory.GetItem(21)->GetID()==201001);}
 for(bool dye:{false,true}){auto c=seed();near_upgrade(c);if(dye)c.inventory.GetItem(21)->color=999;prepare(c);
  CHECK(AwardItemExperience(&c,1)==TransferResult::Delivered);auto* item=c.inventory.GetItem(21);
  CHECK(item->GetColor()==(dye?999u:8u)&&item->GetCharges()==-1&&item->IsAttuned());
  CHECK(item->GetOrnamentationIcon()==72&&item->GetOrnamentHeroModel()==-7);}
 {auto c=seed();near_upgrade(c);c.lore=true;c.inventory.GetItem(21)->definition.LoreGroup=12;database.items[201001].LoreGroup=12;
  prepare(c);CHECK(AwardItemExperience(&c,1)==TransferResult::Delivered);}
 for(int conflict=0;conflict<3;++conflict){auto c=seed();near_upgrade(c);c.lore=true;
  c.inventory.GetItem(21)->definition.LoreGroup=12;database.items[201001].LoreGroup=12;
  if(conflict==0)c.inventory.other_lore=true;if(conflict==1)c.pet_lore=true;
  if(conflict==2){c.inventory.slots[0]=EQ::ItemInstance{};c.inventory.slots[0].definition.LoreGroup=12;}
  prepare(c);CHECK(AwardItemExperience(&c,1)==TransferResult::Declined&&!database.updates);}
 {auto c=seed();near_upgrade(c);EQ::ItemInstance aug;aug.definition.ID=77;c.inventory.GetItem(21)->aug[0]=&aug;
  prepare(c);CHECK(AwardItemExperience(&c,1)==TransferResult::Delivered&&c.inventory.GetItem(21)->GetAugmentItemID(0)==77);}
 {auto c=seed();near_upgrade(c);EQ::ItemInstance aug;c.inventory.GetItem(21)->aug[0]=&aug;database.items[201001].AugSlotType[0]=2;
  prepare(c);CHECK(AwardItemExperience(&c,1)==TransferResult::Declined&&!database.updates);}
 {auto c=seed();prepare(c);CHECK(AwardItemExperience(&c,1)==TransferResult::Delivered&&!c.packets&&database.updates==1);}
 {auto c=seed();c.inventory.GetItem(21)->SetCustomData(NightcapItemXP::Key,"1:999:123");prepare(c);
  CHECK(AwardItemExperience(&c,1)==TransferResult::Declined&&!database.queries);}
 {auto c=seed();database.items.erase(601001);prepare(c);CHECK(AwardItemExperience(&c,1)==TransferResult::Declined);}
 {auto c=seed();enabled=false;prepare(c);CHECK(AwardItemExperience(&c,1)==TransferResult::Declined);}
 {auto c=seed();c.level=0;prepare(c);CHECK(AwardItemExperience(&c,1)==TransferResult::Declined);}
 {auto c=seed();c.loaded=false;prepare(c);CHECK(AwardItemExperience(&c,1)==TransferResult::Declined);}
 // Paid awards use the actual same item method, including all failure boundaries.
 {auto c=seed();prepare(c);database.paid=true;
  CHECK(ApplyItemExperience(&c,136500,c.pp.aapoints)==TransferResult::Delivered);
  CHECK(c.pp.aapoints==0&&c.pp.aapoints_spent==13&&c.epp.expended_aa==5);
  CHECK(c.saves==0&&c.aa_packets==2&&database.updates==1);
  c.pp.aapoints=2;prepare(c);database.paid=true;CHECK(ApplyItemExperience(&c,136500,c.pp.aapoints)==TransferResult::Delivered);
  CHECK(c.pp.aapoints==0&&c.pp.aapoints_spent==15&&c.epp.expended_aa==7);}
 for(int failure=1;failure<=9;++failure){auto c=seed();prepare(c);database.paid=true;database.failure=failure;
  CHECK(ApplyItemExperience(&c,136500,c.pp.aapoints)==(failure<6?TransferResult::Declined:TransferResult::Uncertain));
  CHECK(c.pp.aapoints==3&&c.pp.aapoints_spent==10&&c.epp.expended_aa==2&&!c.aa_packets);
  CHECK(!c.inventory.puts&&c.quarantines==(failure<6?0:1));}
 for(int invalid=0;invalid<7;++invalid){auto c=seed();
  if(invalid==0)c.pp.aapoints=0;
  if(invalid==1)c.valid_aa=false;
  if(invalid==2)c.pp.aapoints_spent=UINT32_MAX;
  if(invalid==3)c.epp.expended_aa=UINT32_MAX;
  if(invalid==4)c.inventory.slots.clear();
  if(invalid==5)c.inventory.GetItem(21)->definition=database.items[601001];
  if(invalid==6)c.dead=true;
  prepare(c);CHECK(ApplyItemExperience(&c,136500,c.pp.aapoints?c.pp.aapoints:1)==TransferResult::Declined&&!database.updates);}
 {auto c=seed();near_upgrade(c);prepare(c);database.paid=true;c.packet_failure=true;
  CHECK(ApplyItemExperience(&c,1,c.pp.aapoints)==TransferResult::Uncertain);
  CHECK(database.committed&&c.quarantines==1&&c.pp.aapoints==0&&c.epp.expended_aa==5);}
 {auto c=seed();prepare(c);database.paid=true;c.inventory.fail_put=true;
  CHECK(ApplyItemExperience(&c,1,c.pp.aapoints)==TransferResult::Uncertain);
  CHECK(database.committed&&c.quarantines==1&&c.pp.aapoints==0);}
 {auto c=seed();prepare(c);database.paid=true;AttuneItem(&c);
  CHECK(database.updates==1&&c.pp.aapoints==0&&c.pp.aapoints_spent==13&&c.epp.expended_aa==5);}
 {auto c=seed();c.pp.aapoints=55;prepare(c);database.paid=true;AttuneItem(&c);
  CHECK(database.updates==1&&database.queries==4&&c.pp.aapoints==0&&c.pp.aapoints_spent==65&&c.epp.expended_aa==57);
  CHECK(ReadMetadata(c.inventory.GetItem(21)->GetCustomDataString(),1001,0).progress==NightcapItemXP::Award(55*50,c.GetLevel()));
  CHECK(c.aa_packets==2&&c.saves==0&&c.inventory.puts==1);
  prepare(c);AttuneItem(&c);CHECK(database.updates==1&&c.pp.aapoints==0);}
 {auto c=seed();c.pp.aapoints=UINT32_MAX;c.pp.aapoints_spent=0;c.epp.expended_aa=0;
  prepare(c);database.paid=true;AttuneItem(&c);
  CHECK(database.updates==1&&c.pp.aapoints==0&&c.pp.aapoints_spent==UINT32_MAX&&c.epp.expended_aa==UINT32_MAX);
  CHECK(c.inventory.GetItem(21)->GetID()==601001);}
 for(int counter=0;counter<2;++counter){auto c=seed();
  if(counter)c.epp.expended_aa=UINT32_MAX-2;else c.pp.aapoints_spent=UINT32_MAX-2;
  prepare(c);database.paid=true;AttuneItem(&c);CHECK(!database.updates&&c.pp.aapoints==3);}
 {auto c=seed();prepare(c);database.paid=true;
  CHECK(ApplyItemExperience(&c,150,2)==TransferResult::Declined&&!database.queries&&c.pp.aapoints==3);}
 for(int blocked=0;blocked<6;++blocked){auto c=seed();
  points_per_level=20;
  if(blocked==0)c.casting=true;if(blocked==1)c.unconscious=true;
  if(blocked==2)c.pp.aapoints=0;if(blocked==3)enabled=false;
  if(blocked==4)c.valid_aa=false;if(blocked==5)points_per_level=0;
  prepare(c);AttuneItem(&c);CHECK(!database.updates&&c.saves==0);}
 std::puts("actual award, failure, publication, metadata and lore cases passed");
 // Invoke the AA's native entrypoint with target, donor and advisory UI state.
 for(int blocked=0;blocked<9;++blocked){
  auto c=seed();auto* target=c.inventory.GetItem(21);target->bound=false;
  EQ::ItemInstance donor;donor.ornamented=false;donor.bound=true;
  if(blocked==1)donor.definition.ID=1002;
  if(blocked==2)donor.ornamented=true;
  if(blocked==3)target->definition=database.items[601001];
  if(blocked==4)c.casting=true;
  if(blocked==5)enabled=false;
  if(blocked==6)donor.aug[0]=&donor;
  if(blocked==7)donor.SetCustomData("unknown","1");
  if(blocked!=8)c.inventory.cursor.push_back(&donor);
  prepare(c);auto result=ConsumeTrainingCopy(&c);
  if(blocked){CHECK(result==TransferResult::Declined&&!database.updates&&!c.inventory.puts);}
  else{
   CHECK(result==TransferResult::Delivered&&database.updates==1&&c.inventory.cursor.empty());
   CHECK(c.inventory.GetItem(21)->IsAttuned()&&c.pp.aapoints==3&&c.aa_packets==0);
   CHECK(ReadMetadata(c.inventory.GetItem(21)->GetCustomDataString(),1001,0).progress==40000000);
   CHECK(database.sql.find("BEGIN NOT ATOMIC")==0&&database.sql.find("instnodrop=1")!=std::string::npos);
  }
 }
 {auto c=seed();EQ::ItemInstance donor;donor.ornamented=false;c.inventory.cursor.push_back(&donor);
  prepare(c);database.failure=6;CHECK(ConsumeTrainingCopy(&c)==TransferResult::Uncertain);
  CHECK(c.inventory.cursor.size()==1&&!c.inventory.puts&&c.quarantines==1);}
}
