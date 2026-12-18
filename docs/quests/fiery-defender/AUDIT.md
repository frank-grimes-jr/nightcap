# The Hole population audit · December 18, 2026

**The public population is a hybrid.** The three Fiery Defender fixes leave other encounters unchanged. A full Kunark population conversion would affect class epics, normal leveling, and native expedition bosses. The strongest further placement finding is the Ghost of Kindle.

## What the data covers

Read-only PEQ exports from production and LocalDev agreed on all 1,200 spawn options at 529 version-zero points and the Hole patrol grids. Production used expansion 1. LocalDev used 0. This comparison evaluates both snapshots at 1. Five homes begin at expansion 6 and were excluded, including the Guardian of the Seal. This leaves **524 eligible homes, 1,195 options, 161 NPC IDs**. None had a public disable, clock, flag or condition restriction. Every eligible pool totaled 100%. This describes spawn definitions. A sleeping zone, placeholder, respawn timer or script can change what players see.

The tables show the **candidate**. Only the Keeper's coordinates differ from the captured homes. [TAKP's pre-revamp index](https://allaclone.takproject.net/zone.php?mode=spawngroups&name=hole) lists 370 homes. It is an independent server reconstruction. It cannot establish the exact 2000 release or Nightcap's intended balance. [EQ Atlas](https://www.allakabor.com/eqatlas/holemap.html) and the [Project 1999 zone guide](https://wiki.project1999.com/Hole) give additional landmarks. Coordinates here use in-game Y, X, Z unless marked world XYZ.

| Candidate comparison | Homes |
| --- | ---: |
| Same normalized names nearby | 106 |
| Some names in common | 115 |
| No name in common at a nearby point | 68 |
| No remaining nearby reference point | 233 |
| Nightcap waypoint and Instance Keeper | 2 |
| Reference points left over in the other direction | 81 |

[All points](points.tsv) · [All names and single locations](names.tsv) · [Unpaired reference homes](reference-gaps.tsv) · [Counts and input hashes](summary.json)

The comparison pairs nearest available points first, one-to-one, in three dimensions. It ignores name case and leading or trailing # and underscores. It keeps internal spelling and distinguishes a chest from a mimic. The 12-unit radius permits rounded coordinates and vertical offsets. With 5, 12 and 25 units there are 273, 289 and 304 pairs. Dense rooms can produce ambiguous matches. The name report pairs each name independently, including alternate rolls at one home. The comparison does not certify levels, weights, respawn times, facing, roaming path history or historical loot. An unpaired entry alone is insufficient reason to remove an NPC.

## Quest and named encounters

| Encounter | Finding and effect |
| --- | --- |
| Keeper of the Tombs | Spawn 16075 was at -179, 266, -290.38. [Archived 2001 reports](https://www.project1999.com/forums/showthread.php?p=2584514) support 803, 567, -670 by the west graveyard. TAKP is 4.12 units away. The candidate keeps the 48-hour base respawn and 34,560-second variance, about ±4h48m under Spawn2::resetTimer. |
| Ghost of Kindle | 15952 is at -88, 176, -304. TAKP places her at 952, 424, -573. [The Enchanter reference](https://wiki.project1999.com/The_Ghost_of_Kindle) and EQ Atlas support the east tower. The target already has pool 15937 with a templebound spirit and Initiate Sirlis. Review that conflict first. Keep NPC 39080 and its Essence of a Ghost. |
| High Scale Kirn | 15965 is at -16, 267, -244.13. TAKP places him at 903, 525, -570. [The Shaman walkthrough](https://wiki.project1999.com/Shaman_Epic) supports the tower, while [the NPC page](https://wiki.project1999.com/High_Scale_Kirn) gives uncertain coordinates near Nightcap's current position. Resolve this before moving either stage. The hand-in NPC 39161 summons 39083 at its location for the Engraved Ring. |
| Caradon, bank and Glohnor | Caradon is within 3.1 units. Three bank chests of race 52 match three mimic homes within 1.1 units. All have a Cell Key loot option, so the name change alone does not block the quest. Ghost of Glohnor rolls at two of eight reference locations. Preserve Caradon's Kyrenna trigger, and the ghost's Mummy of Glohnor trigger and items. |
| Master Yael and Nortlav | Both homes agree within one unit. Yael remains public only at expansion 0–5. Echo of Nortlav also has two eligible homes. Review that overlap before any era cleanup. |
| Other close matches | Jaeil the Wretched, Polzin Mrid, Dartain the Lost, Kejar, Ikurenm, Schnozz and Urwenae all have a match within two units. The Jaeil trade summons the hostile version at the speaker NPC's position. |
| Other departures | No close matches for Stonesoul (15 homes vs 3), Gibartik (12 vs 2), Niltoth (4 vs 1), Ulrik, Tzitzi, Retseth, the muck covered elemental or the ratman guard. Commander Yarik has 2 possible homes vs 10. See the per-name distances. Retseth's reference position is near the old Keeper location. |

## Population and movement

* The reference has 27 revenant homes and Nightcap has none by that name. The tower has 35 possible templebound spirit homes. The reference has 48 elemental crusader homes against 3 here. Broken and ruined constructs, gargoyles and other construct variants occur at 104 homes. City, ruins and temple spirit variants occur at 183. Counts describe possible occupants and can overlap.
* Keep the 14 points with unnamed entries separate from ordinary encounters. The deployed underscore script sets a static appearance. The home, banners and summoned are combat-triggered scene messages. Julei Direaxe supports the Berserker epic. The player script conditionally creates Stone Collector for a later Ranger quest. These observations explain why a zone-wide name filter would be unsafe.
* Native Raid and Grind objectives use 15787 Stonesoul, 15836 Ikurenm, 15730 Tzitzi, 15747 Yarik and 15935 Irslak. The public table also supplies homes to instances. A future conversion must preserve those contracts and separate existing saves from fresh runs. See [dungeon catalog](../../../server-mods/code/common/dungeon_catalog.h) and [spawn selection](../../../server-mods/code/zone/dungeon_service.cpp).
* All 57 used grids have multiple waypoints. [Terrain checks](terrain-review.tsv) screened all 524 homes and 3,125 waypoints on the matching production and LocalDev collision map. Rays start 8 and 2 units above each point. The nearer surface is flagged if it is over 2 units above or over 12 below the point, if clearance is under 6, or if both rays miss. The five flagged homes are 15891 (Dormant Watcher, 31.57 units above detected ground), 15989 (fallen erudite or heretic), 21768 (elemental pool), 21839 (rock golem) and 21887 (Stonegrinder). The 53 flagged waypoints span grids 1, 25, 29 and 54–57. Inspect flight, water, roofs, moving models and actual pathing before treating these as faults. Terrain file columns use world XYZ.
* [Keeper proof](keeper-geometry.json) uses the [existing native map and nav probes](../master-yael/native/README.md). Center and four offsets share floor -671.71875 with 80 units of checked clearance. Four approaches passed in both directions. Two rays from nearby positions are clear, two longer rays meet terrain. Confirm close-range targeting and return home in game.

## Reproduce

1. Export [points.sql](points.sql) and [grids.sql](grids.sql) using headered MariaDB batch output in a read-only consistent transaction for each environment. Use UTF-8 without BOM, CRLF, filenames `points.tsv` and `grids.tsv`. Keep these inputs outside the output directory. Save the linked TAKP index locally as `reference.html`. Receipt hashes include the local file line endings.
2. From the checkout root run `python -B tools/audit_hole.py INPUT OUTPUT` against the December 18 preimage. This verifies the Keeper's old location before substituting the candidate point in memory. Conditional spawn rows require review. Refetching the public index can change its hash and counts.
3. With the retained isolated probes available run `python -B tools/hole_terrain.py INPUT/grids.tsv OUTPUT`. The script checks both native binaries and assets against the retained Yael evidence before use. No game service is started. For player tests see [the release checklist](README.md).
