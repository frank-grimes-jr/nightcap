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
	assert(Mana(0) == 0 && Mana(1) == 5 && Mana(5) == 25 && Mana(20) == 25);
	assert(Channel(65, 0) == 65 && Channel(65, 1) == 67 && Channel(65, 10) == 75);
	assert(Channel(91, 5) == 95 && Channel(99, 5) == 99);
	for (auto id : {4499, 4503}) {
		assert(Recast(id, 0, 0) == 0 && Recast(id, 0, 1) == 10);
		assert(Recast(id, 20, 5) == 50 && Recast(id, 70, 10) == 70);
	}
	assert(Recast(4670, 0, 5) == 0 && Recast(5938, 0, 5) == 0);
	assert(RemedyCost(167, 34.99f) == 134 && RemedyCost(167, 35) == 167 && RemedyCost(0, 1) == 0);
	assert(EvasiveAccuracy(-1) == -1 && EvasiveAccuracy(100) == 122 && DefensiveOffset == 30);
	for (int f = 0; f <= 125; ++f) {
		for (int g = 0; g <= 125; ++g) {
			int first = f, second = g;
			LimitStun(first, second);
			assert(first <= f && second <= g && first >= 0 && second >= 0);
			assert(first * 100 + second * (100 - first) <= 8500);
			if (f * 100 + g * (100 - f) <= 8500) { assert(first == f && second == g); }
		}
	}
	assert(Preserve(167, 0, true) == 167 && Preserve(RemedyCost(167, 34), 5, true) == 114);
	assert(Preserve(185, 8, true) == 158 && Preserve(310, 5, false) == 233);
	assert(SpellDamage(-100, 7) == -120 && SpellDamage(-100, 0) == -100 && SpellDamage(500, 5) == 500);
	assert(Direct(1640) && !Direct(1518) && Periodic(1620) && !Periodic(1640));
	assert(Support(95) && Support(96) && !Support(62000) && !Direct(62000) && !Periodic(62000));
	assert(Melee(0) == 0 && Melee(1) == 2 && Melee(10) == 10);
	assert(Elemental(1671) && Elemental(1678) && !Elemental(1670) && !Elemental(1679));
}
