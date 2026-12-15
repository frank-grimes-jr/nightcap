from setup import *
from combat import records
base=Path('server-mods/code')
o=a/'tuned'
files=['client_mods.cpp','effects.cpp','spells.cpp']
for f in files:
 s=(base/'zone'/f).read_bytes()
 assert s.replace(b'\r',b'')==run(b,'cat',w+'/source/zone/'+f).replace(b'\r',b''),f
 (o/f).write_bytes(s)
ids=sorted({k%200000 for table,k,name in records() if table=='items'})
catalog='\n'.join('\t'+', '.join(map(str,ids[i:i+10]))+',' for i in range(0,len(ids),10))
header="""#pragma once

#include <algorithm>
#include <cstdint>

class Client;
namespace KunarkSustain {
// Keep aligned with the reviewed item families in docs/qa/kunark/combat.csv.
inline constexpr uint32_t Families[] = {
CATALOG
};

inline bool EligibleItem(uint32_t id)
{
	return id >= 200000 && id < 800000 &&
		std::binary_search(std::begin(Families), std::end(Families), id % 200000);
}

inline bool Raid(uint32_t zone_id, uint32_t npc)
{
	if (zone_id != npc / 1000) { return false; }
	switch (npc) {
	case 86014: case 89154: case 91093: case 94009: case 96089:
	case 102112: case 103055: case 103056: case 103080: case 105153:
	case 108509: case 108510: case 108511: case 108512: case 108513: case 108517:
		return true;
	default:
		return false;
	}
}

inline int Points(int pieces) { return std::clamp(pieces, 0, 5); }
inline int Mana(int pieces) { return 3 * Points(pieces); }
inline float Channel(float chance, int pieces)
{
	// Never erase better AA or focus results. Movement still applies afterwards.
	return std::max(chance, std::min(95.0f, chance + 2.0f * Points(pieces)));
}

inline int Recast(uint32_t spell, int existing, int pieces)
{
	return spell == 4499 || spell == 4503 ? std::max(existing, 10 * Points(pieces)) : existing;
}

int Equipped(Client *c);
}
""".replace('CATALOG',catalog).replace('#include <cstdint>','#include <cstdint>\n#include <iterator>')
(base/'common/kunark_sustain.h').write_text(header)
def patch(f,before,after):
 p=base/'zone'/f
 s=p.read_bytes()
 end=b'\r\n' if b'\r\n' in s else b'\n'
 assert s.count(before.encode())==1,before
 p.write_bytes(s.replace(before.encode(),after.encode().replace(b'\n',end)))
patch(files[0],'#include "nightcap_rest.h"','''#include "nightcap_rest.h"
#include "../common/kunark_sustain.h"
#include "nightcap_progression.h"
#include "entity.h"
#include "npc.h"''')
patch(files[0],'int64 Client::CalcManaRegen(bool bCombat)','''int KunarkSustain::Equipped(Client *c)
{
	if (!c || !zone || RuleI(Expansion, CurrentExpansion) != 1 || zone->GetInstanceVersion() != 0 ||
		c->GetLevel() <= 50 || c->GetLevel() > 60 || !c->GetAggroCount()) {
		return 0;
	}
	const auto area = zone->GetZoneID();
	if (area < 86 || area > 108 || NightcapProgression::EffectiveEra(c) != 1) { return 0; }
	for (const auto &entry : entity_list.GetNPCList()) {
		auto *npc = entry.second;
		if (!npc || !Raid(area, npc->GetNPCTypeID()) || !npc->CheckAggro(c)) { continue; }
		int pieces = 0;
		for (int slot = EQ::invslot::slotCharm; slot <= EQ::invslot::slotWaist; ++slot) {
			auto *item = c->GetInv().GetItem(slot);
			if (item && EligibleItem(item->GetID()) && ++pieces == 5) { break; }
		}
		return pieces;
	}
	return 0;
}

int64 Client::CalcManaRegen(bool bCombat)''')
patch(files[0],'regen += item_bonus;', 'regen += item_bonus;\n\tregen += KunarkSustain::Mana(KunarkSustain::Equipped(this));')
patch(files[1],'#include "nightcap_heroic_cast.h"','#include "nightcap_heroic_cast.h"\n#include "../common/kunark_sustain.h"')
patch(files[1],'auto focus = GetFocusEffect(focusReduceRecastTime, spell_id);','''auto focus = GetFocusEffect(focusReduceRecastTime, spell_id);
		if (spell_id == 4499 || spell_id == 4503) {
			focus = KunarkSustain::Recast(spell_id, focus, KunarkSustain::Equipped(this));
		}''')
patch(files[2],'#include "../common/kunark_epics.h"','#include "../common/kunark_epics.h"\n#include "../common/kunark_sustain.h"\n#include "nightcap_progression.h"')
patch(files[2],'channelchance += channelchance * channelbonuses / 100.0f;', '''channelchance += channelchance * channelbonuses / 100.0f;
				if (IsClient() && slot < CastingSlot::MaxGems && attacked_count > 0 && !quick_buff) {
					const int pieces = KunarkSustain::Equipped(CastToClient());
					if (pieces && NightcapProgression::AllowsSpell(CastToClient(), spell_id)) {
						channelchance = KunarkSustain::Channel(channelchance, pieces);
					}
				}''')
