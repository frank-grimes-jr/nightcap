# East Commonlands travel

December 18, 2026. OVH live for owner testing from main 2443ad8e8,
isolated from d58087480. Reliquary and Fiery Defender were excluded.
[Deployment receipt](kunark-travel-live.json). Player acceptance remains open.

## Production verification

The live era ceiling was 1. Verified four NPC bindings, all 100 destinations,
the four terrain hashes, six source spells and door 2055. The first private
fixtures lacked the directory settings and the global crystal quest. Both
were included before activation. The staged and installed Perl checks
each passed 93 assertions. No SQLite installation on the host was required.

The operator took the deployment and GM locks and verified zero players.
It retained the exact originals and candidates under
/opt/nightcap/backups/kunark-travel-20261218-v1. All seven
host and container hashes matched. At 2026-12-18T18:33:02.813138+00:00 the
operator sent the supported Quest 22 reload without resetting timers.
Observed 12 acknowledgments and zero quest errors. The follow-up verified
all five services and fifteen native process lifetimes unchanged.

For recovery compare all seven current files to the receipt before swapping
the retained originals under the same locks. Stop on any later changes.
Repeat the no-timer-reset reload and verify health. Preserve all player state.

## What changes

Hail Khalure (999525), Khaleid (999527) or Merrin (999810) in public East
Commonlands. Each guide rechecks the server release and character completion
of The Road to Kunark on every request. A saved link needs the same access
as a new one. These are public arrivals. No route grants a discovery,
task credit, private run, key or immunity from nearby enemies.

| Guide | Destination | Zone ID | World X, Y, Z | Heading | Local PEQ reference |
| --- | --- | ---: | --- | ---: | --- |
| Khalure | Dreadlands | 86 | 7717, 2484, 1051 | 0 | 1517, existing ring |
| Khalure | Skyfire Mountains | 91 | 2732, -3186, -167 | 0 | 1736, adjusted height |
| Khalure | Emerald Jungle | 94 | 3500, -3100, -340 | 0 | 1737 |
| Khaleid | Dreadlands | 86 | 9658, 3047, 1052 | 249 | 1516 |
| Khaleid | Skyfire Mountains | 91 | 787, -3097, -158 | 372 | 1738 |
| Khaleid | Emerald Jungle | 94 | 3504, -1259, -341 | 431 | 1739 |
| Merrin | Field of Bone | 78 | 1845, -2980, 11 | 259 | PoK door 2055 |

The Wind and Relocation spells supply distinct class arrival points.
Read spell base fields in order 2, 1, 3 for X, Y, Z. The ring generator
uses heading zero. Skyfire's druid arrival is 4.75 above the floor at
-171.75, down from 10.75. The original spell is unchanged. The Field of
Bone book goes to Plane of Knowledge when enabled. No new return book was
added. Use Nightcap Recall for a direct return to East Commonlands.

Waypoint Master (999239) lists only groups with eligible discoveries.
The complete catalog has Antonica (49), Kunark (26), Odus (7), Faydwer
(15) and Planes (3). Kael and Chapterhouse follow their Antonican entrances.
Ocean of Tears is under Faydwer and Erud's Crossing under Odus. Zone names
are alphabetical, five per line. Pathfinder progress still counts all 26
crystals even when Veeshan's Peak is hidden below level 55.

## Pairing and recovery

Start from the earned Kunark and expedition release. The December 18
LocalDev snapshot still had expansion 0 and only the original 74 rows.
Do not activate Kunark by hand. Compare the selected runtime to the source
before installation. The November 12 Fear route from bc191346 is deployed
evidence missing from the preceding Git catalog. Keep its level 46 limit.

Back up and install these seven scripts together under the active
/srv/nightcap tree, matching server-mods relative paths.

- plugins/tunnel_residents.pl and plugins/tunnel_resident_data.pl
- plugins/tunnel_spires.pl and plugins/tunnel_spire_data.pl
- plugins/tunnel_travel.pl and plugins/tunnel_travel_data.pl
- quests/ecommons/Waypoint_Master.pl

Confirm the existing plugins/personal_era.pl and the three numeric quest
adapters. Reload quests and plugins on all workers without resetting timers.
Check worker responses, quest errors and each hail. For rollback restore the
seven saved files as one set and repeat the reload. No database migration,
door edits, native build, cache regeneration or client update. Leave player
discoveries and task records intact.

## Checks

Use Strawberry Perl with DBI and DBD::SQLite for the in-memory SQL suite.
Run from the checkout root.

```powershell
perl tools/tests/kunark_travel.t
perl tools/tests/kunark_waypoints.t
perl tools/tests/tunnel_residents_quests.t server-mods
perl tools/tests/tunnel_spires_quests.t server-mods
perl tools/tests/tunnel_travel_quests.t .
python -B -m unittest discover -s tools/tests -p 'test_tunnel*.py'
```

The five travel suites passed 183 assertions. Marker visuals passed 19 more.
The tunnel and personal era task suites passed 69 and six Python checks. The private builder
ran tools/build_map_probe.py against the four LocalDev maps. All seven
arrivals had ground within eight units and at least twelve units of
headroom at center and four offsets of four units. Raw probes and the
continent inventory are under E:/EQ_Local_Dev/artifacts/kunark-travel-1218/.
Geometry checks cannot establish visible placement or combat safety.

## Player checks on a paired realm

1. Hail all three guides before completing The Road to Kunark. Verify
   Classic service and no Kunark links. Say `ring skyfire`, `spire dreadlands`
   and `travel fieldofbone`. Stay in the tunnel. Check Sky and Fear at
   levels 45 and 46.
2. After the final Chronicler hail, repeat with the same character. Try all
   seven rows above. Compare /loc in Y, X, Z order. Confirm open ground,
   visibility, nearby enemies, distinct ring and spire positions, no falling
   damage and public zones. Try repeated clicks and casting. Confirm Merrin's
   original ten routes and their return books still work.
3. Hail the Waypoint Master before discovery and again after discovering
   East Commonlands, Field of Bone, Toxxulia Forest, Greater Faydark and
   Plane of Fear. Check the five groups in order, counts, alphabetical
   destinations, All continents link and direct zone names. Attempt an
   undiscovered zone. Recheck a locked character with an old Kunark link.
4. Compare levels 54 and 55 for Veeshan's Peak. Verify the guardian seal,
   separate Explorer and Pathfinder progress, and single primary recall
   after visiting both Karnor crystals. Camp and return to check persistence.

## Wiki review

Stage tools/kunark_travel_wiki.py against a fresh private copy of the
current guide. The copy reflects installed routes for live testing. The Git
mirror lacks the two Kunark articles. Do not publish its older site build.

The Recall 20261217-recall-v1 receipt matched all 661 files. The private
main build excludes the other test features. Travel changes only Home,
Features, Tunnel, Travel, Waypoints, Kunark, Travel in Kunark, Change Log
and search. The public guide remains on Recall v1. No
commands, catalog values, zone pages, items or client instructions change.
The 654-page guide built and the wiki, refresh, search and equipment tests
passed. Three existing language failures in Combat and Kunark equipment
remain. The eight edited pages meet the sentence limits and add no flagged
labels. The October 24 source ledger still requires review.
Do not advance it or publish the private guide from this evidence.
