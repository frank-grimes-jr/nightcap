// Linked against verified instruction slices from RoF2's AA window.
#include <array>
#include <cstdint>
#include <iostream>
#include <memory>
#include <string>
#include <unordered_map>
#include "zone/aa_ability.h"
#include "../../server-mods/code/common/item_xp_aa.h"

extern "C" int NativeEnumerates(int id);
extern "C" int NativeTabWordOffset(const void *record);
extern "C" int NativeClassAllowed(const void *record, int class_id);

int main()
{
	std::unordered_map<int, std::unique_ptr<AA::Ability>> abilities;
	std::unordered_map<int, std::unique_ptr<AA::Rank>> ranks;
	if (!NightcapItemXPAA::Install(abilities, ranks)) { return 1; }
	const auto &ability = *abilities.at(NightcapItemXPAA::Family);
	const auto &rank = *ranks.at(ability.first_rank_id);
	std::array<uint32_t, 0x90 / 4> record{};
	// Recall rank 22200 is type 1 (General). RoF2 supports the 16 native
	// primaries. The separate Hailstone preview supports primary class 17.
	record[0x48 / 4] = 1;
	record[0x68 / 4] = 131071u << 1;
	if (!NativeEnumerates(22200) || NativeTabWordOffset(record.data()) != 0) { return 1; }
	for (int primary = 1; primary <= 16; ++primary) {
		if (!NativeClassAllowed(record.data(), primary)) { return 1; }
	}
	std::cout << "Nightcap Recall 22200 listed in General for 16 RoF2 classes\n";
	record[0x48 / 4] = 3;
	if (NativeTabWordOffset(record.data()) != 14 || NativeEnumerates(50001) ||
		NativeEnumerates(49999) || !NativeEnumerates(49998)) {
		std::cerr << "Historical control or native list boundary failed\n";
		return 1;
	}
	record[0x48 / 4] = ability.type;
	record[0x68 / 4] = ability.classes;
	const bool listed = NativeEnumerates(rank.id) != 0;
	const int tab = NativeTabWordOffset(record.data());
	const bool paladin = NativeClassAllowed(record.data(), 3) != 0;
	const bool warrior = NativeClassAllowed(record.data(), 1) != 0;
	std::cout << "rank=" << rank.id << " enumerated=" << listed
		<< " tab_word_offset=" << tab << " PAL=" << paladin << " WAR=" << warrior
		<< " cost=" << rank.cost << " title_sid=" << rank.title_sid << '\n';
	return listed && tab == 0 && paladin && warrior && rank.cost == 0 && rank.title_sid == 50001 ? 0 : 1;
}
