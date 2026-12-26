# Timorous Deep dock repair

December 26, 2026. The owner authorized main, OVH live QA including
disconnect and public wiki delivery for the dock repair from fd96f64c9.
Main 4ce3413fa deployed. [Production receipt](translocators-live.json).
The in-game checks below remain open.

## Live deployment

Admission reopened at 2026-12-26T20:51:43.910161+00:00. The gateway closed with one
player online. The server reported zero players before the clean stop.
A verified stopped PEQ dump and quest archive remain on the separate
volume at `/mnt/archive/nightcap-dock-translocators-20261226-v1`. Operator,
preimages, manifest and guarded recovery SQL are in
`/opt/nightcap/releases/dock-translocators-20261226-v1`. Do not replay activation.
The seven new paths were absent before the install. On recovery check
each hash in the receipt before retiring any file.

Checked all twelve rows, the server and container quest hashes, five
terrain and water pairs, 188 staged and installed Perl assertions,
722 gameplay contracts and 49 protected state groups.
Of 11293 saved rows, 8561 remained byte-equivalent by field hash
and 2732 expired under the existing seven-day rule. World startup
rotated the market once from epoch 247 to 248.
All twelve zone workers and three other native processes used the
previous executable hashes. Both shared caches and signed channels
were unchanged. Database, web and tunnel services stayed up. No
Gilded Court, treasure maps, client or unrelated preview was installed.

## Findings and routes

On OVH (expansion 1) and LocalDev (expansion 0), a left join from all 19
translocator definitions through spawnentry to spawn2 found four NPCs
without any spawn binding. The three mainland quests were installed.
Jorbin had no script. Deela only transported players to Butcherblock and
gave boat directions for the other ports. Stock Tradil, Breya and Drabilt
all pointed at Deela. Merely adding the four spawns would leave the first
crossing without a working return.

Each row below gives the **NPC** location in in-game `/loc` order (Y, X, Z).
Each pair of legs operates in both directions. After a transfer the next
NPC is about 12 units away. No direct teleport between the two islands.

| Zone | NPC | ID | /loc | Hail destination | Spawn ID |
| --- | --- | ---: | --- | --- | ---: |
| Oasis of Marr | Tradil | 37066 | 884, -824, -1.75 | Jorbin | 9310101 |
| Timorous Deep, north shore | Jorbin | 96070 | 6050, 3420, 4.25 | Tradil or Breya | 9310104 |
| The Overthere | Breya | 93157 | 3449, 2732, -160 | Jorbin | 9310102 |
| Butcherblock Mountains | Gethia | 68134 | 852, 3181, 11.66 | Deela | 250469 existing |
| Timorous Deep, south dock | Deela | 96071 | -4535, -3254, 17.5 | Gethia or Drabilt | 19779 existing |
| Firiona Vie | Drabilt | 84208 | -4395, 1389, -105 | Deela | 9310103 |

The existing nine Classic/Kunark spawns each had a single 100% entry, no
time window, no condition and no disabled override or active respawn record
on OVH. Besides Gethia and Deela these are Sedina (South Qeynos), Eniela
(Erudin), Jempar (Erud's Crossing), Setikan (East Freeport), Narrik (Ocean
of Tears), Fithop (Butcherblock) and Ionie (North Ro). All nine had scripts.
Ionie's Iceclad route stays subject to the Velious gate. The six later
definitions in Iceclad, revamped Freeport, North Ro, South Ro, Ocean of
Tears and Fallen all had bindings. Do not duplicate them in older zones.
The extra Butcherblock Stumpeh script has no corresponding PEQ NPC or
unique route. The audit establishes configuration, not visible client spawns.

The dock pairings follow the original ports and the two Timorous map
labels. Use classic Oasis 37. Spell 2286 points to revamped South Ro.
The northern marker at world X 3621, Y 5861 is over a floor at -27.76.
Jorbin stands on dry land near the ogre camp instead. The Oasis barge
stops offshore. The native probe found the pier surface at -3.67.

## Pairing and activation

1. Check the actual target release, active quest/plugin paths, all six NPC
   names, the two existing spawn bindings, zone versions and available IDs.
   Recheck spawn, object, door and patrol clearances. Check for versioned
   overrides before relying on numeric script precedence in
   `QuestParserCollection::GetQIByNPCQuest`. Do not raise the Classic
   LocalDev ceiling. Use an earned-Kunark QA target.
2. Generate the two scripts independently with
   `python -B tools/translocators.py` and
   `python -B tools/translocators.py --rollback`. Neither connects to PEQ.
   For an authorized install, take the deployment and maintenance locks,
   close admission, confirm zero players, save and stop game writers,
   verify a fresh PEQ backup and retain exact file/row preimages. On OVH
   never kill an individual worker. Do not use world RPC after stopping.
3. Pair `server-mods/plugins/dock_translocators.pl` with all six numeric
   `server-mods/quests/<zone>/<id>.pl` scripts above using the short names
   oasis, timorous, overthere, butcher and firiona. Leave the stock named
   files in place. Verify the existing December 18
   [travel and personal-era plugins](kunark-travel.md) against the target.
   They recheck the release and each character's completed task 9840
   on hail and selection. A Classic return from Timorous stays available.
   Confirm the guarded SQL commits exactly four groups, four entries and
   four version-zero spawns. Both spawn tables require expansion 1.
   Reconcile uncertain outcomes by reading the actual rows before proceeding.
4. Start the paired game and verify health, installed hashes, quest loading,
   era, state preservation and the expected world-start market rotation
   before reopening. A quest reload alone cannot add spawn points to a
   running zone. Fresh loads use `zone/spawn2.cpp` and saved zones add
   missing eligible points in `zone/zone_save_state.cpp`. No clearing
   existing saves, native rebuild, item cache, client or launcher change.
5. Recovery requires a fresh stopped capture and verified file ownership.
   Rollback verifies every owned content column before removing those
   twelve rows and matching non-corpse public saves only. Foreign state,
   timers, overrides or drift abort the transaction. Investigate before
   retrying. Restore only the paired quest preimages, restart and recheck.
   Preserve characters, earned access, boats, timers and unrelated saves.

## Automated evidence

The five base and water map hashes matched OVH. With `tools/build_map_probe.py`
the 12 positions passed five rays each (center and four cardinal offsets of
four units), with 80 units of overhead clearance and six unobstructed hail
lines. Hosted proximity queries found no competing fixed points, doors or
objects within the four placement rectangles. WaterMapV1 checks found all
12 positions dry. The map probe and its private inputs are under
`artifacts/translocators-1226` in the original workspace.

Run from the game checkout with the absolute repository root in place of
ROOT and the original asset workspace in NIGHTCAP_TEST_ASSETS.

```text
python -B tools/tests/test_translocators.py -v
prove tools/tests/dock_translocators.t tools/tests/kunark_travel.t
perl tools/tests/tunnel_travel_quests.t ROOT
perl tools/tests/tunnel_residents_quests.t ROOT/server-mods
perl tools/tests/tunnel_spires_quests.t ROOT/server-mods
```

All three Python tests and 361 Perl assertions passed. The MariaDB test
uses a fresh network-disabled bootstrap directory. To reproduce, put
compact local mariadb-dump files in the private artifact directory above.
Use --skip-triggers --skip-lock-tables throughout. Capture schema.sql with
--no-data --skip-add-drop-table for spawn2, spawnentry, spawngroup,
spawn2_disabled, respawn_times, zone_state_spawns, npc_types and zone.
With --no-create-info capture npcs.sql for only the six IDs above and
zones.sql for version 0 of zone IDs 37, 68, 84, 93 and 96. No player rows.
Tests include bad NPC identity, duplicate and disabled points, an injected
fourth-insert failure, rollback drift, foreign instance and corpse
protection, a saved public actor and successful reinstall.

## In-game checks still required

1. On a normal Kunark-unlocked character hail Tradil at the Oasis dock.
   Select Timorous Deep. Confirm dry arrival by Jorbin and his two links.
   Choose The Overthere. Hail Breya and reverse both legs back to Tradil.
2. Repeat Gethia to Deela to Drabilt and back. Check both directions near
   guards with appropriate faction. Verify no swimming, falls, instant
   boat triggers, extra NPCs or dead links. Recheck both routes after a
   natural unload and saved-state restore.
3. On a character without The Road to Kunark, hail Tradil and Gethia and
   try a previously saved Timorous link. Neither should grant access.
   On an eligible account try a link during combat, while casting and
   away from the dock. None should move the character. Repeat a valid
   click immediately and check there is only one transfer.
4. Check Fithop and Narrik still offer the Ocean of Tears crossing and
   Sedina and Jempar still serve Erud's Crossing. No new waypoint, task
   completion, key, immunity or faction adjustment is granted.

## Wiki review

Published [the dock guide](https://wiki.nightcapgame.org/travel.html#dock-crossings)
in 20261226-dock-crossings-v2 from ee1eab62e on release/translocators-wiki-1226,
based on the live December 25 wiki. Travel, Travel in Kunark, Features,
Compare rules, Change Log and search were the only six changed outputs.
Verified the prior and new release, pointer rollback, all 967 files over
HTTPS, the home alias and 17 private-path denials. The existing library
and loot timers, Nginx configuration and other pages are unchanged.
The separate NPC directory and augment previews remain unpublished.
Reconcile these guide edits when those previews move forward.
