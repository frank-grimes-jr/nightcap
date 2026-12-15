exec(open('artifacts/epics/forge.py').read().split("if __name__")[0])
p=zone/'zone.cpp'
for following in ('		MerchantList ml;','		if (npc_id != e.merchantid) {'):
 a='	for (const auto& e : l) {\n'+following
 edit(p,a,'''	for (const auto& e : l) {
		// Summon Orb is earned from the Master of Elements. Restocks must not sell it.
		if (e.item == 19436 && (e.merchantid == 9902 || e.merchantid == 99312 ||
			(e.merchantid >= 99251 && e.merchantid <= 99253))) { continue; }
'''+following)
