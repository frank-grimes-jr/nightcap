# Dimensional Armory

The level-50 Magician ability summons Dimensional Armory Ring (item 990055). A held Magician in any class slot can use it. Right-click the carried ring to list 22 equipment locations. An empty location link stores one compatible item from the cursor. An occupied location link returns its item to an empty cursor. The ring works before summoning a Magician pet. The character's existing Magician equipment also appears here. The loadout persists independently of the ring, and summoned Magician pets use it.

THJ documented the level-50 ring, extradimensional space and Magician-pet equipment. Its archived rank 16001 has one hour of reuse. Nightcap retains its existing 15-item Magician capacity, equipment types and hand conflicts. The ring uses a native chat list of slot links. [THJ Magician guide](https://thj.gileadgames.net/classes-and-abilities/classes/mage/) · [Rank archive](../thj-all-class-aa-20261019/thj-ranks.json) · [Nightcap pet equipment](../thj-pet-scaling-20261018/IMPLEMENTATION.md)

## Build and activation

Pair the zone with `server-mods/plugins/multiclass.pl` and `server-mods/quests/global/global_player.lua`. The Ancient Chronicler's class-adoption path reloads held classes, publishes the AA table and grants Armory immediately when a level-50+ character adopts Magician in slot two or three. Connect and level-up checks cover existing Magicians, later level gains and retry. The adoption fixture is `tools/tests/test-dimensional-armory-adoption.pl`.

Ship the guarded [item definition](../../../server-mods/sql/2026-12-05-dimensional-armory.sql), matching AA catalog, AA client strings, rebuilt zone and refreshed item cache together. Item spell 305 is the stock RoF2 Identify entry. The server supplies the actual armory interaction and suppresses the follow-up spell cast for this item. The ring requires no new client executable or spell row. Its source uses `zone/client_pet_armor.cpp`, `zone/client_packet.cpp`, `zone/pet_armor.h`, `zone/client.h` and the AA activation path.

Prepare the item row during the release maintenance window. An existing conflicting row aborts the install. Recovery should close the summon/click route while leaving the item and all character equipment definitions in place. The ordinary Pet Armor interface remains available to recover stored items.

## Player QA

1. At level 50 in the Arena, use a Magician and a character with Magician in a secondary slot. Activate the earned AA with an empty cursor. Expect one ring and a one-hour AA timer. Try again while cooling down. Check a level-49 character cannot summon one.
2. Move the ring into a carried slot and right-click. Verify the Magician loadout appears in chat. With no pet summoned, put one wearable item on the cursor and select its empty equipment slot. Summon the Magician pet and inspect its equipment. Confirm bonuses and that the other class pets retained their own loadouts.
3. Return the item to an empty cursor. For an augmented or customized item, compare its augments, charges, color and other instance fields before and after. Try two-handed/offhand conflicts, a 16th item, a full cursor and a stale link to an already emptied slot.
4. Camp, relog, zone, bank the ring and resummon the pet. Gear should persist. After banking the ring, old chat links should decline transfers. Release Magician at the Chronicler and retry the ring. Reclaim any stored gear through ordinary Pet Armor.
5. Recheck common item clicks, other pets' equipment, normal Commonlands Recall and native Inventory > Pet Armor. No gameplay or client-rendering acceptance has been recorded for this candidate.

The native entry-point fixture, two-packet ring dispatch checks and isolated MariaDB install/retry/collision rehearsal are in [the regression suite](../../../tools/tests/test_dimensional_armory.py). The adjacent [pet equipment test](../../../tools/tests/test_pet_equipment.py) covers the existing paged Inventory tab.
