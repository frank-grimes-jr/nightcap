# Cultural crafting in Kunark and Mastercrafted chests

21 December 2026. First two phases of the access and balance work. See [requirements](requirements.json), [review](reviews.json), [SQL rehearsal](rehearsal.json) and [recipe plan](plan.json). Deployment and owner acceptance are separate.

## Crafting access

The prior audit found 944 configured outputs and a complete path to 467. The fresh production capture at 12:37 UTC reproduced those counts. The new smithing recipes 31500–31513 and entries 260000–260098 restore the missing 477. All 1,041 existing final recipes still award their same Ascended items. Their stations, inputs, skill checks and trivial values stay unchanged.

One Sarnak Blood per subcombine keeps a Kunark drop in every new route. A Sarnak zealot in Burning Woods is one source. Recipes use min_expansion 1 and remain available going forward. The manual and selected recipe resolvers check enabled and container, with no personal expansion check here. This is not a new personal lock on crafting or trade. Keep the original Velious and later materials behind their own acquisition gates. The new recipes unlock no other finished items in the modeled graph.

- The 380 metal pieces use 12 alternate infused metal subcombines plus Infused Skyiron Scales. Use the original cultural metal and hammer, one Celestial Temper, one Sarnak Blood and the stock shown in the smithing window. Hammers return on success and failure. Both original and new recipes coexist. Look for the (Kunark) suffix.
- The 97 tailoring pieces use Worn Erudite Sewing Kit 17806. The kit fits all required materials. Make it at the Erudite forge in Paineel or Erudin using Sarnak Blood, High Quality Metal Bits, Water Flask, Needle Mold and Thimble Mold. The later recipe 29113 stays disabled.
- Learnability, faction, access, costs, other players to supply components, and combine success still matter. This is a route audit. No claim of 944 manual playthroughs. Older paired Full Plate variants such as 4296 and 4297 have identical manual inputs. Use a selected recipe for those. None of the 14 new combinations overlaps another recipe with the same component IDs at that station.

## Chest hosts

The third visible socket changes from unused to Type 22 on the 41 Ascended Mastercrafted chest-only items. Existing copies benefit. Keep Type 7 and 21 intact. Normal, Basic, Imbued and non-chest items have no edits. One active trophy per character. Standard trophy restrictions still apply. The extra Peak effect needs personal Kunark access, level 60, a Peak trophy in the chest and a matching Type 7 Prismatic Dragonstone in each qualifying piece. No set, stat, spell or proc changes.

## Reproduction and scope

Run tools/cultural_access.py with the private before/db.json.gz fixture. Run tools/rehearse_cultural_access.py with the same argument to test the exact [forward](forward.sql) and [inverse](rollback.sql) in disposable MariaDB 10.11.19 with networking disabled. The [compact witness](routes.json) traces one source per dependency. tools/check_cultural_access.py rebuilds it from the private supply capture. Replay with python -B tools/tests/test_cultural_access.py. Set CULTURAL_FIXTURE to the original fixture and add --native in a C++17 environment. Run tools/tests/test_cultural_sets.py and tools/tests/test_cultural_armor.py too.

Private workspace under E:/EQ_Local_Dev/artifacts/cultural-access-1221. Static CA-13 and CA-14 passed independent review. The tests compare 1,933 item rows across 285 columns and every recipe and entry. Native checks cover all 7,872 combinations of 41 chest IDs, six trophies at four qualities, two fitting Dragonstone designs at four qualities, plus wrong slot, duplicate, removal, grade and era controls. The test includes the production Refresh implementation, insertion checks, Peak calculation and the real material consumption planner with fixture items. No combat retune, encounter certification, owner QA or signed client change.

## Owner gameplay checks

1. Loot Sarnak Blood in Burning Woods. At the West Freeport cultural forge search for Infused High Quality Rings (Kunark). Combine one Large Brick of Enchanted Ore, High Quality Metal Rings, Sarnak Blood, Celestial Temper and Smithy Hammer. Verify one ring on success and a returned hammer. Retry with no blood, surplus blood, manual and selected combines. Missing materials must consume nothing.
2. Make two rings for Luminant Heraldic Girdle 5415 and three for Breastplate 5411. Use the existing final recipes at West Freeport or South Qeynos. Expect Ascended 623884 and 623887. Recheck Imbued Field Plate Girdle 27826 still gives 623414.
3. In Paineel or Erudin use recipe 31513. In the new kit make a Terrorantula Swatch from two Terrorantula Silks, then Infused Terrorantula Silk using Celestial Temper. Complete Fulvous Steelweave Belt 2619. In East Cabilis make Infused Skyiron Scales 31510 and the matching folded sheet 31509. Finish a Fearsome Skyiron piece.
4. On a level 60 Mithaniel Marr paladin with Kunark access inspect existing and fresh 623887. Expect 7, 21 and 22. Insert an armor Dragonstone such as Bastion 786443 and a Peak trophy such as Phara Dar’s Aegis 963224. Compare the incremental 2 AC, 25 HP and 20 mana separately from both augments. Try a second trophy. Remove each component in turn. Verify item custody and recalculation after zoning and reconnect. Check 623411 and the Normal chest lack the new socket. Repeat with druid 624406 and ranger 624419.

## Release and recovery

Use the current main commit and the retained production image. No build or binary switch. Match the previous production receipt, complete fixture hashes and cache before staging. Close admissions only when empty, drain, stop game, retain a full stopped backup, snapshot protected state and ensure no drift. Apply the transaction once. Restart to rebuild items. Verify all workers and their binaries, the 41-byte cache projection, full SQL postimages, saves, market and gateway before opening. Once opened, recheck and recapture.

The exact guarded inverse is for the closed, stopped pre-admission window only. Verify the restored SQL and original cache before reopening. Once anyone can combine or socket, preserve all earned history and inserted augments. Use a new coordinated forward correction after review. Never overwrite player state with a prior backup. Refresh the acquisition audit after relevant loot or vendor changes. No LocalDev runtime modification.

## OVH verification

Main ec7b097e0 is live. The empty-realm rollout reopened at 13:03:11 UTC
on 21 December. A new production capture confirmed the exact 41 third
socket changes, 14 recipes and 99 entries. All earlier recipes, entries
and all 944 Normal items in the capture remained unchanged. The deployed binary
and signed client pairing stayed intact. See [the verified receipt](production.json). Manual gameplay
acceptance and publication of the staged guide remain open.
