# Augment slots for dungeon rewards

Deployed December 12, 2026 on [LocalDev](local-verified.json) and [production](production-verified.json) after owner authorization for main and empty-server maintenance. In-game acceptance remains pending. Fully exit and reopen RoF2 before inspecting previously cached items. No client update is needed.

Both v2 packages use source `c8b73ad622b304fefaa73314af18669af7e0fa9c`. The final production progression parent differs from the preliminary build. Reproduce the final parent with compose.py and its reviewed link receipt before packaging. The LocalDev and production installers use the same package version to pair their evidence. Each server passed rehearsal, backup verification, closed startup and independent verification after reopening with 12 workers. The native checks cover 441 dungeon entries and 128 Lantern entries. The release changes 390 item definitions and preserves the progression task projection. The earlier local v1 rehearsal was never activated.

## Coverage and balance

All 384 equippable shared and final drops at 960000–960425, plus six expedition miniboss drops at 961010–961012 and 961030–961032, use Classic socket order. This covers Normal, Polished and Ascended gear, including existing instances and outstanding Keeper claims. The 42 containers, eight expedition augment definitions and separate Warhelm quest reward retain their original layouts.

| Equipment | Number of definitions | Slot types in order |
| --- | ---: | --- |
| Head, arms, hands, chest, legs and feet | 88 | 7, 21, 22 |
| Wrist | 12 | 7, 21 |
| Other armor and jewelry | 146 | 7 |
| Melee and bows | 144 | 4, 20 |

Each item has one ordinary stat socket. Type 21 and 20 are cosmetic. Each of the six eligible positions can take one type 22 hunt augment. Raid and hunt augments compete for that same position. Both wrists remain outside the hunt mask. Higher quality grants no extra slots. A full outfit has the same socket budget as comparable Classic gear. As a level-50 stress check, six matching top-tier expedition embers would add at most 870 raw HP and mana before character effects from those six positions at 145 per insert. Existing level, fit, stacking, ownership and capped heroic rules apply. Empty sockets confer no bonus.

## Verification and operation

The native socket test checks compatibility for all 390 equipment definitions and uses the server’s actual insert predicate on the gloves and bracers. The stopped-state guard checks all six positions across 11 ownership and recovery tables, including previously virtual ornament positions. The tests cover 440 loot definitions plus the native contracts, fixed identities, unchanged base stats, graphics, effects and all six positions. Run the dungeon and item stat unittest suites, then rehearse.py against temporary LocalDev rows. Use dungeon_catalog.py followed by dungeon_refresh_contract.py for regeneration. The appearance-only compiler preserves the prior graphics audit. Historical installs stay frozen.

Capture each verified predecessor with capture.py. build.py verifies its retained link inputs, reproduces the installed zone and compiles the new dungeon checks and validator. compose.py reproduces the separate progression and socket links, then relinks the verified progression input set with only dungeon_service.o replaced. Its 144 other link inputs stay identical. Capture the completed progression installation with capture_progression.py and verify its task data before and after the socket change. package.py seals the source files, target-specific cache layout, guarded SQL pair and retained helpers. Run prepare on disposable public tables before installation. Require exact replay and inverse, byte comparisons outside reviewed fields, and matching SQL and native checks. Production streams the fixture from the seven public tables, reads the previous cache in place and reserves space for the fixture, two caches, backup, binaries and headroom.

Wait for zero players, close admission, drain, recheck and cleanly stop the entire game. Preserve all player state, take and verify a stopped backup, apply only the reviewed item changes and start the matching zone with the regenerated cache. Keep world, loader, spells, quests and the signed client. Verify saved state, market, 12 stable zone workers, full item fingerprints, startup checks and admission. Verify independently after reopening. Never replay a partial activation. Hold closed on uncertainty. The inverse is for rehearsal only. After use, removing a socket could strand saved augments. Require an ownership audit across all storage and a reviewed preservation plan before any reversal. Never restore stale inventory.

## In-game checks

1. Fully exit RoF2, reconnect and inspect existing Polished Elder Lanternwatch Gloves 960229. Expect the gold gauntlet icon, worn plate, and visible slots 7, 21 and 22. Inspect Polished Keeper Runeseeker Bracers 960082 for 7 and 21 only. The mantle and necklace should have type 7.
2. Use a compatible type 7 stat augment and a type 22 hand-compatible hunt augment. Check bonuses, use a compatible type 21 ornament and confirm the base appearance returns on removal. Verify the client rejects a wrist hunt insert. Check the longbow and knuckles for 4 and 20. Zone and relog to verify persistence.
3. Complete a Raid from the Keeper outside Befallen, claim the personal reward and compare its sockets with an existing piece of the same design. Check a Grind reward, a final drop and a bag. Bags should have no augment slots. Check that original stats, item training and click effects are intact.

The wiki review covers Raid & Grind, Features, Equipment, Zone Hunt and Recent changes. No changed commands, home feature list, zone locations or base item statistics. Wiki publication is separate.

The merged wiki preview built 625 pages. Article, search, equipment, experience and Build Lab browser checks passed. The Python Build Lab provenance check remains open. The earlier effects.cpp and ruletypes.h hashes differ from the frozen inputs, and this release changes neither. The October 24 refresh ledger still requires a broader review. Public publication remains pending.
