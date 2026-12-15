from lib import *
base=Path('server-mods/code')
def replace(file,old,new):
 p=base/'zone'/file
 s=p.read_bytes()
 assert s.count(old.encode())==1
 p.write_bytes(s.replace(old.encode(),new.replace('\n','\r\n' if b'\r\n' in s else '\n').encode()))
replace('loot.cpp','#include "common/loot.h"','#include "common/loot.h"\n#include "common/kunark_single_roll.h"')
replace('loot.cpp','for (uint32 k = 1; k <= (lte.multiplier * global_loot_multiplier); k++) {','''const bool single = NightcapKunark::SingleRoll(
			RuleI(Expansion, CurrentExpansion), zone->GetZoneID(), zone->GetInstanceID(),
			zone->GetInstanceVersion(), is_global, GetNPCTypeID(), loottable_id, lte.lootdrop_id
		);
		const uint32 attempts = lte.multiplier * global_loot_multiplier;
		for (uint32 k = 1; k <= (single && attempts ? 1u : attempts); k++) {''')
replace('loot.cpp','AddLootDropTable(lte.lootdrop_id, drop_limit, minimum_drop);','''// Retain the probability gate, but never produce a second copy.
				AddLootDropTable(lte.lootdrop_id, single ? 1 : drop_limit, single && minimum_drop ? 1 : minimum_drop);''')
replace('client_packet.cpp','// These direct hub teleports','''// The original Peak seal must never take the linked-door fallback below.
	if (!within_distance && zone->GetZoneID() == 108 && zone->GetInstanceVersion() == 0 &&
		RuleI(Expansion, CurrentExpansion) == 1 &&
		(currentdoor->GetDoorDBID() == 7818 || currentdoor->GetDoorDBID() == 7819)) {
		return;
	}

	// These direct hub teleports''')
for file in ['zone/loot.cpp','zone/client_packet.cpp','common/kunark_single_roll.h']:
 put(b,w+'/source/'+file,(base/file).read_bytes())
print(run(b,'sh','-ec',f'cd {w}; ninja -C build -j3 zone > pacing.log 2>&1; tail -2 pacing.log; sha256sum build/bin/zone').decode())
