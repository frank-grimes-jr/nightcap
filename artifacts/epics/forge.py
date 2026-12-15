from pathlib import Path
import re,json
root=Path('server-mods')
code=root/'code'
zone=code/'zone'
def edit(p,old,new,n=1):
 s=p.read_bytes()
 cr=b'\r\n' in s
 def enc(x):return x.replace('\n','\r\n' if cr else '\n').encode()
 assert s.count(enc(old))==n,(p,old[:40],s.count(enc(old)))
 p.write_bytes(s.replace(enc(old),enc(new)))
rows=[(1,10908,810908,'jagged blade'),(2,5532,805532,'water sprinkler'),(3,10099,810099,'fiery defender'),(4,20487,820487,'swiftwind'),(4,20488,820488,'earthcaller'),(5,14383,814383,'innoruuks curse'),(6,20490,820490,'nature walkers scimitar'),(7,10652,810652,'celestial fists'),(8,20542,820542,'singing short sword'),(9,11057,811057,'ragebringer'),(10,10651,810651,'spear of fate'),(11,20544,820544,'scythe of the shadowed soul'),(12,14341,814341,'staff of the four'),(13,28034,628034,'orb of mastery'),(14,10650,810650,'staff of the serpent'),(15,8495,608495,'primary claw'),(15,8496,608496,'secondary claw'),(16,68299,668299,'kerasian axe')]
if __name__!='__main__':raise SystemExit
(code/'common/kunark_epics.h').write_text("""#pragma once
#include <cstdint>

namespace KunarkEpics {
struct Reward {
	int profession;
	uint32_t original;
	uint32_t ascended;
};

inline constexpr Reward Rewards[] = {
"""+''.join(f'	{{{c}, {i}, {j}}}, // {k}\n' for c,i,j,k in rows)+"""};

inline constexpr const Reward *Find(uint32_t id)
{
	for (const auto &r : Rewards) {
		if (r.original == id) { return &r; }
	}
	return nullptr;
}

inline constexpr int Task(int profession) { return 9850 + profession; }
inline constexpr int Activity(uint32_t id) { return id == 20488 || id == 8496 ? 1 : 0; }
}
""")
p=code/'common/paladin_weapon_grip.h'
s=p.read_text()
a=s.index('	const char *augments[]')
b=s.index('template <typename Item>\nstd::string AscendSQL')
start=s.index('	std::string sql = "UPDATE inventory')
end=s.index(' WHERE character_id=',start)
pre=s[end:b]
where='''template <typename Item>
std::string InstanceWhere(uint32_t character, int16_t slot, const Item &item)
{
	const auto before = item.GetCustomDataString();
	if (!before.empty() && (!Supported(item.GetID()) || !PlainMetadata(before, item.GetID()))) { return {}; }
	std::string sql = "'''+pre
s=s[:start]+s[start:end]+'''";
	const auto where = InstanceWhere(character, slot, item);
	return where.empty() ? std::string{} : sql + where;
}

'''+s[b:]
s=s.replace('template <typename Item>\nstd::string UpdateSQL',where+'template <typename Item>\nstd::string UpdateSQL')
p.write_text(s)
p=zone/'client.h'
edit(p,'bool AscendPaladinEpic();','''bool AscendPaladinEpic();
	bool AscendLegacyEpic(uint32 original);
	bool CanEarnEpic(int profession);
	void RecordEpic(uint32 original);''')
p=zone/'inventory.cpp'
edit(p,'#include "client.h"','#include "client.h"\n#include "common/kunark_epics.h"\n#include "nightcap_progression.h"')
s=p.read_text()
a=s.index('bool Client::AscendPaladinEpic()')
b=s.index('bool Client::TogglePaladinWeaponGrip',a)
body=s[a:b]
body=body.replace('bool Client::AscendPaladinEpic()','bool Client::AscendLegacyEpic(uint32 original)').replace('	using namespace NightcapPaladinGrip;', '''	using namespace NightcapPaladinGrip;
	const auto *reward = KunarkEpics::Find(original);
	// The Magician's Orb is summonable. Possession never proves the four-element turn-in.
	if (!reward || reward->profession == 13 || !CanEarnEpic(reward->profession)) { return false; }''').replace('database.GetItem(810099)','database.GetItem(reward->ascended)').replace('if (!definition) { return false; }','''if (!definition || CheckLoreConflict(definition)) {
		Message(Chat::Yellow, "Check your existing Ascended reward before exchanging this epic.");
		return false;
	}
	int matches = 0;
	for (int16 slot = EQ::invslot::GENERAL_BEGIN; slot <= EQ::invslot::GENERAL_END; ++slot) {
		const auto *item = m_inv.GetItem(slot);
		if (item && item->GetID() == original) { ++matches; }
	}
	if (matches != 1) {
		Message(Chat::Yellow, "Place exactly one matching original epic in a top-level pack slot.");
		return false;
	}''').replace('inst->GetID() != 10099','inst->GetID() != original').replace('!PlainMetadata(inst->GetCustomDataString())','(original == 10099 ? !PlainMetadata(inst->GetCustomDataString()) : !inst->GetCustomDataString().empty())').replace('if (grip.empty())','if (original == 10099 && grip.empty())').replace('const auto sql = AscendSQL(CharacterID(), slot, *inst);','''const auto where = InstanceWhere(CharacterID(), slot, *inst);
			if (where.empty()) { return false; }
			const auto sql = "UPDATE inventory SET item_id=" + std::to_string(reward->ascended) + where;''').replace('			if (sql.empty()) { return false; }\n','').replace('Fiery Defender','epic')
s=s[:a]+'''bool Client::CanEarnEpic(int profession)
{
	return profession >= 1 && profession <= 16 && IsMulticlassMember(profession) &&
		(profession == 3 || NightcapProgression::EffectiveEra(this) >= 1);
}

void Client::RecordEpic(uint32 original)
{
	const auto *reward = KunarkEpics::Find(original);
	if (!reward || !CanEarnEpic(reward->profession)) { return; }
	const int task = KunarkEpics::Task(reward->profession);
	if (IsTaskActive(task)) { UpdateTaskActivity(task, KunarkEpics::Activity(original), 1); }
}

bool Client::AscendPaladinEpic()
{
	return AscendLegacyEpic(10099);
}

'''+body+s[b:]
p.write_text(s)
p=zone/'perl_client.cpp'
for name,ret,arg in [('CanEarnEpic','bool','int'),('RecordEpic','void','uint32'),('AscendLegacyEpic','bool','uint32')]:
 logic='if (self) { self->RecordEpic(id); }' if ret=='void' else f'return self && self->{name}(id);'
 edit(p,'bool Perl_Client_AscendPaladinEpic(',f'{ret} Perl_Client_{name}(Client* self, {arg} id)\n{{\n	{logic}\n}}\n\nbool Perl_Client_AscendPaladinEpic(')
 edit(p,'	package.add("AscendPaladinEpic"',f'	package.add("{name}", &Perl_Client_{name});\n	package.add("AscendPaladinEpic"')
for name,ret,guard in [('CanEarnEpic','bool','Bool'),('RecordEpic','void','Void')]:
 edit(zone/'lua_client.h','int GetClass2();',f'{ret} {name}(int id);\n	int GetClass2();')
 edit(zone/'lua_client.cpp','int Lua_Client::GetClass2()',f'{ret} Lua_Client::{name}(int id) {{\n	Lua_Safe_Call_{guard}();\n	return self->{name}(id);\n}}\n\nint Lua_Client::GetClass2()')
 edit(zone/'lua_client.cpp','	.def("GetClass2"',f'	.def("{name}", &Lua_Client::{name})\n	.def("GetClass2"')
forge="""# No trade window exchange. The server pins a single pack instance before changing its ID.
my %epics = (
"""+''.join(f"    '{k}' => [{c}, {i}],\n" for c,i,j,k in rows)+""");

sub EVENT_SAY {
    if ($text =~ /^hail$/i) {
        quest::say("The Paladin epic quest now awards Ascended Fiery Defender directly. Bring no payment. Place one original epic in a top-level pack slot.");
        for my $name (sort keys %epics) {
            my ($class_id, $item) = @{$epics{$name}};
            next unless $client->CanEarnEpic($class_id);
            if ($class_id == 13) {
                quest::say("The Master of Elements grants the Ascended Orb for the four elements. Summoned orbs cannot be exchanged.");
            } else {
                quest::say("For a free exchange, say [ascend $name].");
            }
        }
        return;
    }
    return unless $text =~ /^ascend (.+)$/i;
    my $entry = $epics{lc $1} or return;
    my ($class_id, $item) = @$entry;
    return if $class_id == 13 || !$client->CanEarnEpic($class_id);
    if ($class_id == 3) { $client->AscendPaladinEpic(); }
    else { $client->AscendLegacyEpic($item); }
}

sub EVENT_ITEM {
    $npc->ReturnHandinItems($client);
    quest::say("Keep your items and coins. Hail me to see your exchanges.");
}
1;
"""
for z in ['ecommons','poknowledge']:
 (root/'quests'/z/'Epic_Forgemaster.pl').write_text(forge)
