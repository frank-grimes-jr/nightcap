# Velious instances and exploration

[Regular OVH activation and owner QA status](release.md) supersede the pre-release installation status below.

December 26, 2026 candidate. Local content reads and private fixture tests do not establish deployment or owner gameplay acceptance.

## Content and boundaries

The existing Keeper offers 12-hour personal Grind and Raid runs in six more zones. Complete both expansion credentials and enter the public zone. Hail its floating eye within 50 units. Each row lists the journal IDs in Grind and Raid order, the eye in player `/loc` order (Y, X, Z), and the objectives. The last enemy waits for all other objectives in Raid. Grind retains respawns. The tasks show personal credit. Existing members, inventory, receipts, journal indices, campaign objectives and the Classic item ID range stay intact.

| Zone | Tasks | Eye at /loc | Required enemies in journal order |
| --- | --- | --- | --- |
| The Warrens | 9766, 9767 | 760, -930, -38.47 | High Shaman Drogik, The Muglwump, King Gragnar |
| The Tower of Frozen Shadow | 9768, 9769 | 108, 200, -2.5 | Librarian, Zorglim the Dead, Incoherent spirit |
| Velketor's Labyrinth | 9770, 9771 | 593, -65, -153.44 | Failed Experiment, Khelkar Icepaw, Lord Doljonijiarnimorinar, Velketor the Sorcerer |
| The Crystal Caverns | 9772, 9773 | 487, 315, -75.47 | Foreman Rixact, Foreman Smason, Queen Dracnia |
| Dragon Necropolis | 9774, 9775 | -100, 2012, 2.5 | Warmaster Utvara, Vilefang, Queen Raltaas, Zlandicar |
| Siren's Grotto | 9776, 9777 | 196, -21, 2.5 | Fellspine, Helsia Mindreaver, Priestess Sercema, Mistress Latazura |

Each Boss entry selects an existing, unconditional version-zero spawn and NPC type in the private copy. This makes the named objective deterministic at its point. Only the final Raid objective is withheld. Public spawn choices and timers stay unchanged. Both modes use original NPC definitions, spell lists, health, abilities and loot. No tuning or scaling is included. Personal clear items come from the same shared level-band tables as Kunark. Generic clear titles still count personal completions. Classic and planar conquest keep their original lists.

The original 74-waypoint Explorer includes Kael and Chapterhouse. Kunark Pathfinder keeps its own 26 destinations. Velious Pathfinder uses a set 113, suffix 995701 (sets 102–109 already belong to the Reliquary), for the 19 public crystals in [the placement list](../../config/velious-waypoints.json). That file uses server X, Y, Z order. Approach the crystal within 25 units in each horizontal axis and 30 vertically. The East Commonlands Waypoint Master reports progress, lists discovered destinations by continent and rechecks credentials before each recall. Original VP still requires level 55. Temple of Veeshan, Growth and Mischief require 46. No shortcut or private copy is added to Sleeper's Tomb. The Temple and both planes remain public to preserve encounter triggers and conditional spawns. Kael retains the existing Ashen Compact instance and its original waypoint.

## Installation and recovery

1. Check `python -B tools/velious_expeditions.py --check`. Review the six definitions in [the journal list](../../config/velious-expeditions.json), their generated `zone/velious_expeditions.h` and the 19 map hashes on the actual target. Compare the preceding 33 dungeon rows, 100 waypoint destinations, Kunark journals and exploration titles with the paired live source. LocalDev lacked the Kunark expedition rows during the survey. Local evidence cannot substitute for the actual release preflight.
2. Include `zone/kunark_expeditions.h`, the generated header and `zone/dungeon_service.cpp` in the paired build with the expansion policy. Preserve the existing dungeon revision, Hate content and player ledgers. Verify the native DungeonAction binding. Install `quests/global/Instance_Keeper.pl`, `quests/global/999240.pl`, `quests/ecommons/Waypoint_Master.pl` and paired `plugins/personal_era.pl` and `plugins/tunnel_travel.pl`. This component needs no new client files or item cache.
3. During authorized maintenance, close admission, verify no players, stop writers and back up content, scripts and saved state. Use the MariaDB client without `--force` for [the generated migration](../../server-mods/sql/2026-12-26-velious-expeditions.sql). It rejects occupied IDs and existing player associations. It checks each spawn pair, zone landing and required service template before writing. Each keeper copies 999233 in a temporary table, changing only the new ID and short-zone surname. Any SQL exception rolls back the transaction.
4. Verify six new service NPCs and groups (997960–997965), six spawn entries, 25 placements (9940042–9940066), 19 waypoint rows, 12 tasks, 54 activities and one title. Compare every pre-existing NPC row and each player table to the stopped preimage. Pair the startup with the parent release and confirm 39 journal entries per mode and 119 waypoint destinations. Check new spawns on naturally resumed public saves as well as clean boots. Do not delete zone saves.
5. On failure hold admission, inspect the actual database and logs, and reconcile any uncertain result before continuing. Never rerun an uncertain insert. Before play, remove only exact inserted rows after verifying ownership and absence of references, with the matching earlier build and scripts. After progress, keep definitions, membership, rewards, discoveries and titles. Use a compatible forward repair. Never restore old player state.

## Evidence and repeatable checks

The LocalDev PEQ survey found all 21 objective pairs under version zero and the era 2 filters. The retained QA map probe sampled the center and four points offset by four units for each of 25 placements. All five rays hit ground, with at least eight units of headroom and no more than four units of elevation difference. The configured Z is 2.5 above the center hit. Run `python -B tools/velious_expeditions.py --check --maps-dir <base-directory>` on a copy of the target maps. This geometric check leaves player safety, room access, water, NPC behavior and visual appearance for in-game QA.

The native and Python suites passed 19 checks across `test_velious_expeditions`, `test_kunark_expeditions`, `test_hate_keeper`, `test_legacy_keeper`, `test_dungeon_lifecycle` and `test_dungeon_journal`. Run each from the checkout with `python -B -m unittest discover -s tools/tests -p test_velious_expeditions.py`, substituting each module's filename. Perl passed 207 checks across `velious_waypoints.t`, `kunark_waypoints.t`, `kunark_travel.t`, `instance_keeper_visuals.t` and `waypoint_visuals.t`. Run with `perl tools/tests/velious_waypoints.t` or the corresponding filename.

`python -B tools/tests/rehearse_velious_expeditions.py` exercises the generated SQL in a new, network-isolated MariaDB 10.11 container. It reads empty schemas and selected public content from LocalDev, tests a mismatched objective, injects failure just before commit, verifies the insertion and keeper copies, and rejects replay while comparing table checksums. It removes only its own container. The rehearsal passed. A paired server boot and saved-player gameplay checks remain open.

## Owner in-game QA

1. Before earning Velious, try a saved Velious destination, a typed name and a Keeper join. Expect no movement, discovery, title, membership or run. Confirm an earned Kunark run still works with the server on era 2. Check the original Everfrost Kael eye, East Commonlands Hate eye and Karnor's Castle. Reconnect during an existing run and check its journal.
2. With both credentials, visit each point in the JSON. Inspect crystal collision, visual model, nameplate, ground height, aggro and routes back to the main entrance. In The Warrens use the Paineel side. In Siren's Grotto start from Western Wastes and check nearby roaming animals before recalling. Cross twice. Confirm one discovery, no private-copy discovery, and one title after all 19. Reconnect and test East Commonlands recall by link and typed name. Check that the 74 and 26 counts stay separate.
3. At every eye in the table, start Raid then inspect Tasks. Confirm the final target is absent until the earlier kills. Check a pet kill and a grouped player outside 200 units. Only nearby eligible members should see credit. Try an unqualified joiner. Zone out and return, camp, die and recover a corpse. Confirm that dead targets stay down and an occupied reset fails. Check personal full completion in history and one reward, including pending claim with full bags.
4. Repeat for Grind with normal respawns and all objectives present. Compare each named enemy's HP, abilities, spell behavior and native loot with public terrain. Record navigation issues, unreachable floors, damage, sustain, time to kill, missing task updates and unexpected resets. No NPC tuning until the owner has played these encounters.
