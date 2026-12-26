#pragma once
// Zone-only extension. Keep existing shared item limits, indices and ledger revision.
#include "common/dungeon_policy.h"
#include "zone/velious_expeditions.h"
namespace NightcapDungeon::Expeditions {
inline constexpr Dungeon Additions[] = {
	{102,997950,3,4,23,"karnor"},
	{89,997951,3,4,24,"sebilis"},
	{105,997952,3,4,25,"charasis"},
	{103,997953,3,4,26,"chardok"},
	{90,997954,3,3,27,"citymist"},
	{97,997955,1,3,28,"kurn"},
	{88,997956,2,3,29,"kaesora"},
	{104,997957,2,3,30,"dalnir"},
	{81,997958,2,3,31,"droga"},
	{107,997959,2,2,32,"nurga"},
};
inline constexpr Boss Encounters[] = {
	{102,16667,102124,1,false,"Hangnail"},
	{102,16675,102084,2,false,"Construct of Sathir"},
	{102,16731,102106,3,false,"Verix Kyloxs remains"},
	{102,16786,102112,4,true,"Venril Sathir"},
	{89,18364,89172,1,false,"Arch Duke Iatol"},
	{89,18358,89144,2,false,"Emperor Chottal"},
	{89,18193,89000,3,false,"Tolapumj"},
	{89,18439,89154,4,true,"Trakanon"},
	{105,12257,105160,1,false,"The Undertaker Lord"},
	{105,12247,105157,2,false,"Mortiferous Protector"},
	{105,12359,105116,3,false,"The Crypt Feaster"},
	{105,12465,105153,4,true,"Drusella Sathir"},
	{103,21215,103085,1,false,"Councilman Buzdarloan III"},
	{103,21199,103080,2,false,"Prince Selrach Di`zok"},
	{103,21129,103055,3,false,"Queen Velazul Di`zok"},
	{103,21130,103056,4,true,"Overking Bathezid"},
	{90,3265793,90220,1,false,"Captain of the Guard"},
	{90,3265706,90204,2,false,"Wraith of Jaxion"},
	{90,3265732,90010,3,true,"a black reaver"},
	{97,21715,97074,1,false,"Crackling Bones"},
	{97,16837,97029,2,false,"a burynai flesh reaper"},
	{97,16853,97075,3,true,"Bargynn"},
	{88,16547,88090,1,false,"strathbone runelord"},
	{88,16560,88089,2,false,"reaver of Xalgoz"},
	{88,16554,88073,3,true,"Xalgoz"},
	{104,12701,104079,1,false,"lumpy goo"},
	{104,12750,104043,2,false,"gyrating goo"},
	{104,12744,104077,3,true,"The Kly"},
	{81,3264930,81197,1,false,"a goblin interrogator"},
	{81,3265278,81200,2,false,"Soothsayer Dregzak"},
	{81,3264871,81187,3,true,"Chief RokGus"},
	{107,3264855,107179,1,false,"a sleeping ogre"},
	{107,3264766,107171,2,true,"Overseer Dlubish"},
};
static_assert(DungeonCount == 23 && DungeonCount + std::size(Additions) == 33);
template<class T, size_t A, size_t B, size_t C>
constexpr auto Combine(const T (&original)[A], const T (&added)[B], const T (&velious)[C]) {
	std::array<T,A+B+C> result{};
	for (size_t i=0;i<A;++i) { result[i]=original[i]; }
	for (size_t i=0;i<B;++i) { result[A+i]=added[i]; }
	for (size_t i=0;i<C;++i) { result[A+B+i]=velious[i]; }
	return result;
}
inline constexpr auto Catalog=Combine(Dungeons,Additions,VeliousAdditions);
inline constexpr auto Objectives=Combine(Bosses,Encounters,VeliousEncounters);
inline constexpr int RequiredEra(const Dungeon &d) {
	return d.index < DungeonCount ? 0 : d.index < DungeonCount + std::size(Additions) ? 1 : 2;
}
inline constexpr bool ExpansionKeeper(uint32_t id) {
	for (const auto &d:Catalog) { if (RequiredEra(d) && d.keeper==id) { return true; } }
	return false;
}
inline const Dungeon *Lookup(uint32_t id) {
	for (const auto &d:Catalog) { if (RequiredEra(d) && d.zone==id) { return &d; } }
	return FindDungeon(id);
}
inline const Dungeon *Keeper(uint32_t host,uint32_t instance,uint32_t keeper) {
	for (const auto &d:Catalog) { if (RequiredEra(d) && host==d.zone && keeper==d.keeper) { return &d; } }
	return KeeperDungeon(host,instance,keeper);
}
inline bool Kunark(const Dungeon &d) { return RequiredEra(d)==1; }
}
