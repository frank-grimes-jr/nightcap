// Standalone C++17 boundary tests for the private role candidate.
#include "kunark_roles.h"
#include <cassert>

int main()
{
	using namespace KunarkRoles;
	assert(Points(-1, false) == 0);
	assert(Points(7, false) == 5);
	assert(Points(5, true) == 0);
	assert(KunarkSustain::Raid(108, 108511));
	assert(!KunarkSustain::Raid(108, 108514));
	assert(!KunarkSustain::Raid(107, 108511));
	assert(!KunarkSustain::EligibleItem(4565));
	assert(!KunarkSustain::EligibleItem(960404));
	assert(KunarkSustain::EligibleItem(204565));
	for (int n = 0; n <= 5; ++n) {
		assert(Strike(0, n, 150) == 0 && Strike(-1, n, 20) == -1);
		assert(Strike(600, n, 150) == 600 + n * 150);
		assert(Strike(100, n, 25) == 100 + n * 25);
		assert(Strike(1, n, 150) <= 3);
		assert(PetIncoming(500, n) == 500 - n * 40);
		assert(PetIncoming(-2, n) == -2);
		assert(Spell(100, n, true) == 100);
		assert(Spell(-100, n, false) == -100 - n * 15);
		assert(Spell(-10000, n, true) == -10000 - n * 60);
		assert(Spell(-10000, n, false) == -10000 - n * 300);
		assert(Cost(1519, 100, n, true, true) == 100 - n * 6);
		assert(Cost(1519, 100, n, true, false) == 100);
		assert(Cost(1519, 100, n, false, true) == 100);
		assert(Cost(1518, 100, n, true, true) == 100 - n * 4);
		assert(Cost(96, 100, n, true, true) == 100);
		assert(Cost(1613, 100, n, false, true) == 100);
		assert(Cost(1618, 100, n, false, true) == 100);
		assert(Cost(1620, 100, n, false, true) == 100 - n * 3);
		assert(Cost(673, 100, n, false, false) == 100 - n * 3);
		assert(Cost(42845, 100, n, true, true) == 100);
	}
	assert(!Direct(1613) && !Direct(1618) && !Direct(42845));
	assert(Direct(673) && Direct(1543) && Direct(1605));
	assert(Pet(1574) && Pet(1622) && Pet(2631) && Pet(1678));
	assert(!Pet(0) && !Pet(42845));
}
