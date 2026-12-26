# Velious travel

[Regular OVH activation and owner QA status](release.md) supersede the pre-release installation status below.

December 26, 2026 source candidate. Evidence below uses LocalDev PEQ and
maps read without changing gameplay. No live installation or player acceptance.

## Access

The three East Commonlands guides, the dock translocators and the Waypoint
Master use `plugin::tunnel_travel_era`. This now calls
`plugin::personal_era_effective` for every hail and selection. A character
needs both completed task records (9840 and 9841, activity -1) and a server
release of at least 2. The older helper returned the whole server release
after 9840, which would have exposed the staged Velious rings too soon.
An incomplete task, an isolated 9841 record and a saved link confer no access.
Return trips to Classic remain available on a failed check.

Native `zone/zoning.cpp` checks the destination expansion for normal accounts
on zone requests and in `Client::CanEnterZone`. Check
`NightcapProgression::EvacuateIfLocked` on login. These checks apply to
travel spells and the old boat proximity scripts as well. A scroll, port
or previous visit does not grant a task completion.

LocalDev has 21 version-zero zones at expansion 2. They are IDs 100, 101,
110–121 and 123–129. Kael Drakkel (113) already bypasses the expansion
check at level 50. Keep the original foyer and Explorer discovery. Only
shared Kael has the Velious exits. Chapterhouse (760) remains
a separate legacy level-50 bypass. Stonebrunt (100) and the Warrens (101)
are in Odus. The Temple of Veeshan, Mischief, Growth and Sleeper's Tomb
retain minimum level 46.

Sleeper's Tomb has text `Sleeper's Key` in `zone.flag_needed`. The native
flag test requires a numeric true value. LocalDev East Wastes door 7941
has key item 0. Nelef the Trader still awards key 27265. There is no new
key grant, key requirement, door change or direct tunnel route to the Tomb.
Check entry from Eastern Wastes with and without the item during player QA.

## Public destinations

Hail Khalure (999525) for rings, Khaleid (999527) for spires and Merrin
(999810) for the book arrival in the public East Commonlands tunnel.
Coordinates below are world X, Y, Z. Reverse X and Y for `/loc`. Both
casters share the five Velious destinations. Rings face heading 0.

| Destination | ID | X, Y, Z | Spire heading | PEQ source |
|---|---:|---|---:|---|
| Iceclad Ocean | 110 | 4925, -630, 113 | 425 | 1434 and 1418 |
| Great Divide | 118 | 3651, -3766, -237 | 255 | 1438 and 1423 |
| Wakening Lands | 119 | -3032, -3040, 28 | 85 | 1398 and 1399 |
| Cobalt Scar | 117 | -1634, -1065, 299 | 116 | 1440 and 1425 |
| Stonebrunt Mountains | 100 | 673, -4531, -10 | 47 | 3792 and 3793 |
| Surefall Glade, Khalure only | 3 | -391, -209, 5 | — | 2020 |
| Great Divide, Merrin only | 118 | -1813.22, 0, 393.44 | — | door 2047, heading 0 |

Stonebrunt and Surefall use lower arrival heights for guide travel.
The source spell heights were 14.44 and 8 units above ground. Spell data
stays intact. Merrin's arrival changes no doors. Use Nightcap Recall to
return. The original ten return books and the Field of Bone route remain.

Ionie (34066, spawn 250536) in original North Ro offers Iceclad.
Kurione (110073, spawn 250537) in Iceclad returns to original North Ro.
Both exist in the LocalDev version-zero roster with no disabled row.
Spell 2282 targets replacement North Ro (392). The numeric quest uses 34
and lands on dry shore within 50 units of Ionie. The map has water
below her original dock position. Verify the dock and her visible height.
Kurione's additional one-way trip to Joshel accepts both the old typed
phrase and her clickable link. It keeps the original bandana turn-in.

| Crossing | Destination | X, Y, Z | Heading |
|---|---:|---|---:|
| Ionie to Kurione | 110 | 385, 5321, -17 | 90 |
| Kurione to Ionie | 34 | -844, 787, 1 | 384 |
| Kurione to Joshel's island | 110 | -20266.8, 3985.5, 0 | 0 |

## Verification and pairing

The native raycaster from `tools/build_map_probe.py` checked each of the
ten unique arrival sites on LocalDev `maps/base`. The center and four
cardinal offsets of four units all had a floor within eight units below
arrival and at least 25 units of headroom. All 50 corresponding arrival
samples returned region 0 in the WaterMapV1 check from
`tools/tests/test_translocators.py`. This covers terrain only. Repeat on
target maps before activation and check the actual client for visibility,
fall damage, hostile spawns and movement.

Pair these files with the expansion credential and native release.

- `server-mods/plugins/personal_era.pl`, `tunnel_travel.pl`,
  `tunnel_travel_data.pl`, `tunnel_resident_data.pl`,
  `tunnel_spire_data.pl` and `dock_translocators.pl`.
- `server-mods/quests/nro/34066.pl` and `server-mods/quests/iceclad/110073.pl`.
  Verify the numeric scripts take priority over the stock name scripts.
  Retain the stock files, Joshel's quest and the existing Timorous adapters.
- Retain `tunnel_spires.pl`, `tunnel_residents.pl`, the three numbered
  tunnel adapters, the matching Waypoint Master and global marker script.

Refresh quest plugins and scripts on every worker with the paired release.
The guide and dock changes alone require no extra SQL, cache or client update.
Never run the historical resident or city migration to install a menu.
For recovery keep the credential-aware travel helper while era 2 is
available. Preserve all existing discoveries and task records.

From the checkout root, use Strawberry Perl with DBI and DBD::SQLite.

```powershell
perl tools/tests/velious_travel.t
perl tools/tests/dock_translocators.t
perl tools/tests/tunnel_residents_quests.t server-mods
perl tools/tests/tunnel_spires_quests.t server-mods
perl tools/tests/tunnel_travel_quests.t .
perl tools/tests/kunark_travel.t
perl tools/tests/kunark_waypoints.t
python -B -m unittest discover -s tools/tests -p 'test_tunnel*.py'
$env:NIGHTCAP_TEST_ASSETS='E:/EQ_Local_Dev'
python -B -m unittest discover -s tools/tests -p 'test_translocators.py'
python -B -m unittest discover -s tools/tests -p 'test_velious_kael_sql.py'
```

## Shared Kael

Pair common/content/world_content_service.cpp with **both** world and zone.
The default static instance resolver must skip the shared city unless the
caller explicitly requests 30113. Foyer and managed run IDs stay distinct.
Keep the same stock predicate in spawngroup.cpp, spawn2.cpp and the
missing-spawn repair in zone_save_state.cpp. Do not use per-group fallback
queries in place of the original bulk loader with its NPC spawn limits.
Check the city owner row and its never-expiring global flags at boot.

Only the paired native release can route to this separate copy of zone 113.
With the game stopped, a verified current backup and exclusive deployment
lock, run [kael.sql](kael.sql) once against the reviewed target. This reserves
instance 30113 as global, version 0, never expiring, with owner note
`nightcap-velious-kael`. The migration refuses existing IDs, owners, global
Kael copies and references including player positions, earlier runs, respawns
and saved zone state. It inserts one row. It never enables the stock flag,
rewrites zone points, registers personal members or edits an NPC. A fixed
high ID can advance AUTO_INCREMENT. Verify `Instances:RecycleInstanceIds`
remains true so native allocation uses the first gap.

Compare the 243 original spawn rows and 965 joined spawn entries against
[the preserved Ashen Compact source](../quests/warhelm/local-content.json).
The stock exclusion flag stays in place for every row. Spawn 250501 has
group 0 and no entries. Spawn 26532 in group 16409 references an absent
NPC 9999 at 100% on LocalDev. Neither is repaired here. Entry rows do not
measure live population. The read-only LocalDev reservation, reference,
entrance and stock checks passed. A disposable MariaDB rehearsal verified
the single insert, refusals, rollback after a failed postcondition and
replay protection. No running realm has received this SQL.
Two services remain in the public foyer. The 83 original doors have no
portal destination. Keep both existing foyer exits to Everfrost.

The original exit targets are in
[secondary-content.json](../quests/warhelm/secondary-content.json).
LocalDev native terrain probes passed at all five samples per destination
below, with at least 80 units of open headroom. Skyshrine's old arrival
at world (-326, 425, 43.72) had no floor at any sample. It must not be used.

| Source and zone point | Destination | Arrival /loc Y, X, Z | Heading |
|---|---|---|---:|
| Eastern Wastes 582, number 2 | shared Kael | -11.95, -653.84, 124 | 65.9 |
| Wakening Lands 787, number 2 | shared Kael | -133, 3190, -395 | 384 |
| Skyshrine 950, number 43 | shared Kael | -133, 3190, -395 | 384 |
| Shared Kael 879, number 1 | Wakening Lands | -561, -5043, -195 | 128 |
| Shared Kael 880, number 2 | Eastern Wastes | -6248, 7020, -299 | 381 |

Verify the installed row before opening access. If acknowledgment fails,
inspect that row and the release state under the same lock. Do not replay
or reassign 30113. Preserve all players, corpses, ground state, respawns and
run history. After entry, retain the reservation and recover with matching
instance-aware code. Older zone builds treat all Kael instances differently.

## In-game checks

1. With a normal Kunark character, try `ring qrg`, `spire iceclad` and
   `travel greatdivide` at the three guides before completing 9841.
   Verify no links or movement. Check Field of Bone, Dreadlands and the
   Timorous crossings still work. Try a cast or group port to Iceclad.
2. At level 50 or above, check Drazhul and the Keeper in Everfrost. Enter
   the original foyer. Verify the two exits still go to Everfrost and the
   existing private Compact encounter remains separate.
3. After the final Chronicler hail, test every table row above. Camp and
   reconnect. Verify the public zone IDs, nearby ground, headings, no fall
   damage, no automatic discovery and no links to the Nexus.
4. Hail Ionie near `/loc 787, -889, 2`. Compare Iceclad access before and
   after 9841. Return from Kurione near `/loc 5328, 375, -15`. Check
   rapid repeat clicks, casting and combat. Expect no duplicate move.
5. Ask Kurione about Joshel. Confirm her link carries you to the island.
   Say `Icebreaker` to Joshel the Large and obtain bandana 60333. Recall,
   return to Kurione and hand it in. Expect her thanks and the stock small
   experience award. Check an unrelated item comes back.
6. Confirm discovery recall and access after reconnect. Repeat a saved link
   on a character that has only Kunark. That character must stay behind.
7. Enter from Eastern Wastes and Wakening Lands on two earned characters.
   Confirm both reach the same stock Kael, see each other and the same
   enemies, and can leave by both original exits. Check camping, zoning,
   respawns, corpses and the two return points. Test the Skyshrine arrival
   separately. Confirm entry to 30113 is denied to an unearned character.
