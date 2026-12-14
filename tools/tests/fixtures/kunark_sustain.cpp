#include "common/kunark_sustain.h"
#include <cassert>

int main()
{
	using namespace KunarkSustain;
	static_assert(std::size(Families) == 122);
	assert(std::is_sorted(std::begin(Families), std::end(Families)));
	for (auto id : Families) {
		assert(!EligibleItem(id));
		for (int tier : {1, 2, 3}) { assert(EligibleItem(id + tier * 200000)); }
		assert(!EligibleItem(id + 800000));
	}
	assert(!EligibleItem(662038) && !EligibleItem(963220));
	assert(Raid(108, 108510) && Raid(89, 89154));
	assert(!Raid(108, 108048) && !Raid(89, 108510) && !Raid(32, 32040));
	assert(Mana(0) == 0 && Mana(1) == 3 && Mana(5) == 15 && Mana(20) == 15);
	assert(Channel(65, 0) == 65 && Channel(65, 1) == 67 && Channel(65, 10) == 75);
	assert(Channel(91, 5) == 95 && Channel(99, 5) == 99);
	for (auto id : {4499, 4503}) {
		assert(Recast(id, 0, 0) == 0 && Recast(id, 0, 1) == 10);
		assert(Recast(id, 20, 5) == 50 && Recast(id, 70, 10) == 70);
	}
	assert(Recast(4670, 0, 5) == 0 && Recast(5938, 0, 5) == 0);
}
