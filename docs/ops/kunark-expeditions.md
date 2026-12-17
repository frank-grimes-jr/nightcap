# Earned Kunark expeditions and exploration

Pair zone/dungeon_service.cpp and zone/kunark_expeditions.h with the JSON
catalogs, tools/kunark_expeditions.py and both waypoint scripts. No client
change. Start from the paired tunnel stock image, including the retained
Hate catalog. Confirm unused key ranges and all 33 matching objective spawns.
Back up stopped data and scripts. Compile SQL against actual table columns.
Insert atomically, install scripts and restart the game during closed admission.
Validate counts before reopening. Use undo_sql only against verified added
rows before play. After player activity use forward recovery and retain ledgers.

Keep original journal indices, item bounds, custom encounters and loot.
Kunark uses the existing shared level-band completion pool in both modes,
without inventing Classic exclusive item IDs. Raid gates the last entry and
prevents respawns. Grind allows respawns. VP remains public, level 55, with
the existing five guardian seal. Its crystal is near the Skyfire entrance.
Explorer title set 100 keeps the old 74. Kunark Pathfinder uses set 101.
See the paired placement JSON for coordinates. All 26 maps matched production.
The saved-zone loader adds newly installed spawn points without deleting saves.

## Owner checks

Enter Karnor from each Dreadlands crossing. At x 373, y -90 or 107 find a
Keeper and a crystal. Verify the second discovery gives no duplicate progress.
Try Raid, check Hangnail, Construct of Sathir and Verix before Venril Sathir,
then check claim, re-entry and history. Check Grind separately. Repeat both
modes for the ten lists in config/kunark-expeditions.json, including pets,
epic encounters, loot, death and corpse recovery. Hail the East Commonlands
Waypoint Master. Compare locked, unlocked and level 55 characters. Confirm
one recall link per discovered zone, title separation, and the VP door seal.
Owner in-game confirmation remains pending.

## December 17 verification

Live kunark-expeditions-20261217-v1 from 90d6c5854. Stopped backup verified.
Zone SHA256 00c20a25f04ef70f575d68094d0f0e593a0ccc4d49b23239d895fec3f61b56fc.
17 native and catalog cases, 29 Perl checks. Insert and reversal rehearsed
in isolated MariaDB. Verified 33 spawn/objective pairs, 20 journals with
86 activities, 13 Keepers and 29 markers covering 26 destinations, both
script hashes, 722 previous SQL contracts, 210 tunnel additions, unchanged
player digests, caches, world and shared_memory, 15 processes, gateway open.
Karnor crystal coordinates x 373, y -74 and 123, z 2.5. Journals 9746/9747.
Do not reuse old checksums of spawn2, spawnentry, npc_types, tasks or
task_activities as a current baseline. Wiki source reviewed with the October
ledger drift kept separate. Actual gameplay and public wiki refresh pending.

Public guide verified in 20261217-kunark-expeditions-v2. See docs/releases/kunark-wiki-2/.
