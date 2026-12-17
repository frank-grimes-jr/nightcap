# Kunark tunnel stock

Pair tools/kunark_tunnel_stock.py with common/tunnel_kunark.h and the zone
client_process/client_packet changes. Append after the 1,747 fixed Classic
slots on lists 99300 through 99315. Never reorder across the boundaries.
Do not use an older zone with this stock. Both list and buy require effective
era 1. Class and level for learning are unchanged. The original Classic
sellers of shared scrolls remain accessible. No level requirement to buy.
Use existing item IDs and prices, including primary Fetter 19338.
No drop, exchange, loot, spell, item, quest, rule or client change.

WAR 9, CLR 15, PAL 15, RNG 8, SHD 16, DRU 11, MNK 8, BRD 19, ROG 6,
SHM 15, NEC 15, WIZ 13, MAG 13, ENC 13, BST 24, BER 10. Maximum 288/500.
Two tunnel, four class and 19 personal era tests passed. Temporary MariaDB
copy verified all 210 inserts, exact Classic preservation and exact reversal.
Install only on matched baseline, stopped and backed up. Roll back generated
tuples before restoring earlier zone. Retain player state. No item rebuild.

Owner QA in East Commonlands: confirm a locked character sees old stock and
cannot purchase appended entries. After the Chronicler final hail reopen
Freya for Evasive Discipline and Brynn for Force. Confirm prices, inventory,
level restrictions on learning, seller buybacks and no rare-drop restock.

## Production verification and follow-up audit

Live kunark-tunnel-stock-20261217-v1, e42982ebc. Verified stopped backup,
unchanged player digests, world, shared_memory, items and spells, 15 processes
and reopened gateway. Live zone SHA256
2cc1bb3135afeb8112246b21123fec59b2ea3999be40293c652639f4cccb331f.
All 1,957 merchant rows match the rehearsal. Verified each added item,
spell ID, class mask and base price against the snapshot. Purchase UI and
in-game acceptance pending. Wiki tunnel source updated. Historical refresh
ledger drift remains.

December 17 read-only audit of all 26 expansion 1 version 0 zones: no
Instance Keeper spawns, managed catalog entries, waypoint crystal 999240
spawns, waypoint rows, discovered rows or saved Keeper/marker spawns.
All 74 preexisting waypoint destinations have marker coverage. Karnor (102)
has two Dreadlands arrivals (389,-82,0 and 389,115,0). Safe point 302,18,6
is a separate coordinate. Check both routes and aggro before placing NPCs.

Prioritize Karnor, Old Sebilis, Howling Stones, Chardok, City of Mist,
Kurn's Tower, Kaesora, Dalnir, Droga and Nurga. Treat Veeshan's Peak
separately to preserve the level 55 and dragon seal requirements. Preserve
epic scripts, respawns and raid loot. Add catalog and encounter support
before placing Keepers. Verify both modes, public discovery and gated recall.
Protect title 100 because global/999240.pl counts the entire catalog.
Discovery text points to Plane of Knowledge while Waypoint Master 999239
is in East Commonlands. No travel or instance changes in this release.

Public guide verified in 20261217-kunark-expeditions-v2. See docs/releases/kunark-wiki-2/.
