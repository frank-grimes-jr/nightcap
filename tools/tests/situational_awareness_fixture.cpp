#include "../../server-mods/code/common/situational_awareness.h"

#include <cassert>
#include <cstdio>
#include <cstring>
#include <map>
#include <sstream>
#include <string>
#include <vector>

using uint16 = uint16_t;
using uint32 = uint32_t;
namespace Chat { enum { Skills }; }
namespace EQ { namespace skills { enum { SkillTracking }; } }
namespace BodyType { enum { Animal, NoTarget, NoTarget2, Special }; }
namespace Saylink {
std::string Silent(const std::string& command, const std::string& caption)
{
	assert(command == "#awareness target " + caption);
	return caption;
}
}
struct Pos { float x = 0, y = 0, z = 0; };
float DistanceNoZ(Pos a, Pos b) { return std::hypot(a.x - b.x, a.y - b.y); }
float DistanceSquared(Pos a, Pos b)
{
	float x = a.x - b.x, y = a.y - b.y, z = a.z - b.z;
	return x*x + y*y + z*z;
}
struct Mob {
	uint16 id = 0;
	Pos pos;
	bool npc = true, corpse = false, hidden = false, trackable = true, targetable = true;
	int hp = 10, body = BodyType::Animal;
	std::string name = "Crushbone orc";
	std::time_t born = 31;
	uint16 GetID() const { return id; }
	Pos GetPosition() const { return pos; }
	float GetX() const { return pos.x; }
	float GetY() const { return pos.y; }
	bool IsNPC() const { return npc; }
	bool IsClient() const { return !npc; }
	bool IsPet() const { return false; }
	bool IsMerc() const { return false; }
	bool IsCorpse() const { return corpse; }
	bool IsTargetable() const { return targetable; }
	bool IsInvisible(Mob*) const { return hidden; }
	bool IsTrackable() const { return trackable; }
	int GetBodyType() const { return body; }
	int GetHP() const { return hp; }
	int GetLevel() const { return 20; }
	uint32 GetNPCTypeID() const { return id + 5000u; }
	std::time_t GetSpawnTimeStamp() const { return born; }
	const char* GetCleanName() const { return name.c_str(); }
	const char* GetName() const { return name.c_str(); }
};

struct Entities {
	std::map<uint16, Mob*> mobs;
	const auto& GetMobList() { return mobs; }
	Mob* GetMob(uint16 id) { auto it = mobs.find(id); return it == mobs.end() ? nullptr : it->second; }
} entity_list;
enum { OP_Track };
struct Track_Struct { uint32 entityid; float distance; int level, is_npc; char name[64]; int is_pet, is_merc; };
void strn0cpy(char* dest, const char* src, size_t n) { std::snprintf(dest, n, "%s", src); }
struct EQApplicationPacket {
	std::vector<Track_Struct> rows;
	char* pBuffer;
	int priority = 0;
	EQApplicationPacket(int, size_t bytes) :
		rows(bytes / sizeof(Track_Struct)), pBuffer(reinterpret_cast<char*>(rows.data())) {}
};
struct Zone { struct { float maxclip = 500; } newzone_data; } world;
Zone* zone = &world;
struct Client : Mob {
	unsigned rank = 0, skill = 0, primary = 1, secondary = 0, zone_id = 22;
	int instance = 1, target = 0, path = 0, tracking = 0, messages = 0;
	std::vector<Track_Struct> list;
	std::string popup;
	NightcapAwareness::Selection m_awareness_selection;
	NightcapAwareness::Contact m_awareness_tracked;
	unsigned GetAAByAAID(unsigned family) { assert(family == 17786); return rank; }
	unsigned GetClass() { return primary; }
	unsigned GetSkill(int) { return skill; }
	uint16 GetClassTrackingDistanceMultiplier(unsigned cls) { return cls == 4 ? 12 : 0; }
	std::vector<unsigned> GetMulticlassList() { return {primary, secondary}; }
	unsigned GetZoneID() { return zone_id; }
	int GetInstanceID() { return instance; }
	void QueuePacket(EQApplicationPacket* p) { list = p->rows; }
	void SendPopupToClient(const char*, const char* text) { popup = text; assert(popup.size() < 4096); }
	void Message(int, const char*, ...) { ++messages; }
	void SetTrackingID(uint16 id_) { tracking = id_; m_awareness_tracked = {}; }
	void SendTargetCommand(uint32 id_) { target = id_; }
	void SendPath(Mob* m) { path = m->GetID(); }
	float NativeTrackingRange();
	float AwarenessRange();
	bool WithinNativeTrack(Mob*, float);
	bool CanSenseNPC(Mob*, float);
	bool SendAwarenessTrackingList();
	void SelectAwarenessContact(uint32);
	void OpenAwarenessMap(uint32);
};
#include "../../server-mods/code/zone/situational_awareness.inc"

int main()
{
	using namespace NightcapAwareness;
	Client c;
	c.npc = false;
	Mob orc;
	orc.id = 100;
	orc.name = "Orc <chief> & guard";
	entity_list.mobs = {{orc.id, &orc}};
	c.OpenAwarenessMap(1);
	assert(c.popup.empty());
	for (unsigned rank = 1; rank <= 5; ++rank) {
		c.rank = rank;
		const float limit = 300 + rank * 100;
		assert(c.AwarenessRange() == limit);
		orc.pos = {0, limit, 0};
		assert(c.CanSenseNPC(&orc, c.AwarenessRange()));
		orc.pos.y += 1;
		assert(!c.CanSenseNPC(&orc, c.AwarenessRange()));
	}
	c.secondary = 4;
	c.skill = 200;
	assert(c.AwarenessRange() == 2900 && c.NativeTrackingRange() == 0);
	c.primary = 4;
	assert(c.NativeTrackingRange() == 2400);
	c.rank = 0;
	assert(c.AwarenessRange() == 0 && c.NativeTrackingRange() == 2400);
	c.primary = 1; c.secondary = 0; c.skill = 0; c.rank = 2;
	orc.pos = {0, 499, 0};
	assert(Cell(500,500) == 0 && Cell(0,500) == 3 && Cell(-500,500) == 6);
	for (bool* flag : {&orc.hidden, &orc.corpse}) {
		*flag = true; assert(!c.CanSenseNPC(&orc,500)); *flag = false;
	}
	for (bool* flag : {&orc.trackable, &orc.targetable, &orc.npc}) {
		*flag = false; assert(!c.CanSenseNPC(&orc,500)); *flag = true;
	}
	for (int type : {BodyType::Special, BodyType::NoTarget, BodyType::NoTarget2}) {
		orc.body = type; assert(!c.CanSenseNPC(&orc,500));
	}
	orc.body = BodyType::Animal;
	orc.hp = 0; assert(!c.CanSenseNPC(&orc,500)); orc.hp = 10;
	Mob stranger; stranger.id = 101; stranger.npc = false; stranger.pos.x = 200;
	entity_list.mobs.emplace(stranger.id,&stranger);
	assert(c.SendAwarenessTrackingList() && c.list.size() == 1 && c.list[0].entityid == orc.id);
	c.primary = 4; c.skill = 50;
	assert(c.SendAwarenessTrackingList() && c.list.size() == 2);
	c.primary = 1; c.skill = 0;
	c.OpenAwarenessMap(1);
	assert(c.popup.find("Orc &lt;chief&gt; &amp; guard") != std::string::npos);
	assert(c.popup.find("<td>1</td>") < c.popup.find("<td>+</td>"));
	c.SelectAwarenessContact(1);
	assert(c.target == orc.id && c.path == orc.id && c.tracking == orc.id);
	c.target = c.path = c.tracking = 0;
	orc.pos.z = 100;
	c.SelectAwarenessContact(1);
	assert(!c.target && c.path == orc.id);
	orc.pos.z = 0; c.path = 0;
	for (int state = 0; state < 6; ++state) {
		c.OpenAwarenessMap(1);
		if (state == 0) c.rank = 0;
		if (state == 1) orc.hidden = true;
		if (state == 2) ++c.instance;
		if (state == 3) ++orc.born;
		if (state == 4) orc.pos.x = 900;
		if (state == 5) c.m_awareness_selection.expires = {};
		c.SelectAwarenessContact(1);
		assert(!c.target && !c.path);
		c.rank = 2; orc.hidden = false; orc.pos.x = 0;
	}
	std::array<Mob, 10> npcs{};
	for (unsigned i = 0; i < npcs.size(); ++i) {
		npcs[i].id = static_cast<uint16>(200+i);
		npcs[i].pos = {static_cast<float>(i),0,0};
		entity_list.mobs.emplace(npcs[i].id,&npcs[i]);
	}
	c.OpenAwarenessMap(2);
	assert(c.popup.find("Page 2 of 2") != std::string::npos);
	c.SelectAwarenessContact(1); assert(c.target == 208);
	c.target = c.path = 0;
	c.OpenAwarenessMap(3); c.SelectAwarenessContact(1);
	assert(!c.target && !c.path);
	entity_list.mobs.clear();
	c.OpenAwarenessMap(1);
	assert(c.popup.find("No visible") != std::string::npos);
	assert(c.SendAwarenessTrackingList() && c.list.empty());
}
