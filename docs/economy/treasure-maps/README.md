# Tessa Farcoin • treasure maps

December 26, 2026 · QA release candidate based on 348b9fe51 · revision 2026122601.
[Player walkthrough](guide.md) · [Gilded Court placement and client prerequisites](../gilded-court/README.md)

The server owns one journal per character. It exposes a north-up popup and chat fallback through the player command `#treasure` and Tessa's `Client::TreasureMap` binding. There is no physical chart or lootable chest. Only the quoted amount of carried platinum is charged. No loot rate, ordinary market, crafting recipe, bank balance, Essence spend or other paid specialist changes.

## Policy and tuning

Each tier has eight equally likely locations, two per public version-zero zone. Preserve site indices, paid item IDs and drop UUIDs across updates. The full coordinate and reward lists are in server-mods/code/common/treasure_policy.h. The coordinates there are XYZ. The client uses YXZ.

| Tier | Locations | Guardian | Type 7 distribution if rolled |
|---|---|---|---|
| Weathered | West Commonlands, Northern Desert of Ro, East and South Karana | Dustbound sentinel, level 25 | Level 15, 75% original and 25% polished |
| Gilded | North Karana, Rathe Mountains, Everfrost, Feerrott | Gilded warden, level 45 | Level 45, 85% polished and 15% exalted |
| Royal | Field of Bone, Dreadlands, Frontier Mountains, Overthere | Royal vaultbreaker, level 55 | Level 55, 50% polished and 50% exalted |

Each map rolls one of four crafting supplies and one prize. Equipment draws from six existing tunnel items per tier. Augments draw from eight profiles. Cosmetics use the zone's active ornament pool. The bonus roll grants at most one Essence (900000). Royal requires both server and character Kunark access. Access is checked on quote, purchase and dig. A won cache can still be collected after an access change.

Initial tuning assumes 100 completed hunts of each tier would remove 500,000, 1,000,000 and 2,500,000 pp respectively before resale, with expected bonuses of 3, 8 and 15 Essence. Gilded has the highest expected Essence per platinum. Royal offers the best single-hunt odds and stronger drops. Before opening, compare actual native sell and sell-all payouts against prices including free-trade overrides. Measure time to complete, class difficulty, net currency removal, displaced market demand and Essence supply separately. No balance sign-off.

## Implementation and recovery invariants

* The zone compiles treasure.inc through client_living_economy.cpp. Rebuild the full zone for the Client layout change. Include zone_hunt, command, perl_client, aggro, attack, npc and zone_save_state integrations. Do not copy the modified overlay wholesale over other pending work.
* The 30-second quote is local to the client session. Confirmation requires proximity, line of sight, eligibility and a free interaction state. Sales are locked and rechecked inside the non-replayed debit and journal transaction. A unique generated active_owner rejects concurrent maps. Unknown purchase commits quarantine the session. Reconnect and read the wallet and active map before taking any further action.
* A dig requires a valid ground and line-of-sight check within 16 horizontal and 12 vertical units. Guardians 999850–999852 spawn dynamically, carry the owner's character and map IDs, and are excluded from saved state. They reset on timeout, absence, death, loss of ownership or either party leaving the 120 horizontal or 45 vertical limit. Direct combat is owner and pet only. The kill updates defeated_at conditionally. No ordinary corpse, kill XP, task or faction award is intended.
* Victory persists independently of delivery. The parcel is sealed at purchase. Each item uses a unique character_advloot_claims receipt and NightcapLoot::ReceiveItem in inventory mode. Read existing receipts by character and item before resuming. Set claimed_at only after all items have receipts. On mismatch, pause sales, retain the map, inventory and original receipts, and investigate. Never repeat uncertain writes, issue duplicate items or clear earned history.

## Evidence and remaining gates

In an isolated checkout, set NIGHTCAP_TEST_ASSETS to the original development workspace for read-only terrain, client archive, headers and captured schemas. Run from tools with python -B and the local map, nav, captured EC schemas, MariaDB, fmt and compiler prerequisites. Treat skipped tests as missing evidence.

* tests/test_treasure_maps.py -v passed. The actual C++ map functions ran with simulated clients, NPCs, clock expiry, item cache and inventory API against a network-disabled disposable MariaDB 10.11 instance. The migration, guarded switches and SQL journal ran against real MariaDB using captured court schemas and simplified player and reward tables. All 24 routes closed once. Expected debit 320,000 pp, unchanged bank, gold and second character, 60 receipts. The 12 Essence rolls deliberately exercised threshold boundaries. This sample does not estimate drop rates.
* Negative cases included underlevel or locked Royal, stale or wrong quote, missing item, conflicting balance, failed insert, lost commit acknowledgment, duplicate active owner, instance, elevation, duplicate dig, outside killer, death, disconnect, leash, timeout, partial delivery, failed close and repeat claim. The two injected error messages are expected. Sales refused mismatched revisions, equipment, augments, ornament pools and guardian drift. Pausing preserved claims.
* 408 floor samples and 24 walking polygon checks passed on local files. These checks do not prove end-to-end pathing or line of sight. tests/test_gilded_court.py -v passed all five tests including three new rollback refusals. The three test_classic_model_pfs.py regressions passed.
* Eight affected translation units compiled separately to Windows MSVC C++20 objects against local headers with the Perl binding enabled. Docker access was unavailable. No linked Linux zone, running quest API, actual game inventory, visual or player test, server install, signed client or public publication is claimed.

## Installation and player acceptance

1. Reconcile the selected revision with current main, pending AA work and target overlays. Verify headroom, full backups, target schema and triggers, spell and item cache, effective era, zone version and terrain hashes, NPC IDs and scripts. Review guardian templates, all 18 equipment, 9 materials, 48 augments, Essence and the active ornament catalog. Verify the target exposes the loot and Perl APIs. Rehearse on a disposable game stack before release.
2. During authorized stopped maintenance follow the court runbook for scripts, placement, state preimages and signed decoration assets. Pair Tessa 999840 with the new zone. Install server-mods/sql/2026-12-26-treasure.sql once after the court. DDL commits separately. Inspect any failure before resuming. Verify three new NPC definitions, zero static guardian spawns, an empty ledger and id 1 at the correct revision with sales 0. Preserve unrelated actors and saved state.
3. Verify the running zone hash, bindings, Tessa's closed greeting and player command under controlled admission. Run [sales-on.sql](sales-on.sql) only for an authorized activation. Require exactly one changed row and read back the revision and sales value. A zero count requires investigation. The switch checks content, not the running build. Verify fresh cache contents in game.
4. Test a normal account at the level boundaries, a locked and unlocked Royal buyer, bank-only funds, quote expiry and repeated confirmation. Verify exact carried debit after rezoning. Walk all 24 approaches in QA, compare chart orientation and /loc, inspect spawn height and test melee, spell, pet, swarm, simultaneous owners and bystanders. Verify guardian reset, zone unload, no ordinary loot or progression, and difficulty by class. Force drops only in isolation. Claim at both ends, interrupt with full bags, relog, inspect receipts and prove no replay. Verify normal adjacent fights, court dialogue, market and campfire.
5. To pause, run [sales-off.sql](sales-off.sql) and read back sales 0. Keep the matched zone, Tessa, items, terrain and data available to outstanding owners. Count open maps with `SELECT COUNT(*) FROM nightcap_treasure_maps WHERE claimed_at IS NULL`. Prefer forward fixes. Never remove Tessa with open maps, truncate the ledger, restore player snapshots or use a receipt-unaware binary.

## Player documentation

Reviewed all 86 article sources in the NPC directory checkout dc8fdf52f and the guide refresh report against origin/main including this working tree. Review is still required for this candidate and unrelated work. No existing Farcoin or #treasure entry. Stage [guide.md](guide.md) for Tunnel, link from Features, Commands and Changes, and include a dated Recent Changes note at verified activation. Refresh NPCs by zone and cross-link augment, cosmetic, loot and personal progression guides. Do not advertise guardian corpses as ordinary loot sources. No changes to class, recipe, spell, raid or item definition pages. Leave public assets and approval ledger unchanged until release.
