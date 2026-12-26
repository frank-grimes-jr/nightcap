# The Road to Velious

December 26, 2026. Candidate for in-game QA. This is a personal, nonrepeatable
Quest in the native Quest window. The Adventure Journal campaign and its
Last Lantern ending remain separate. There is no item, spell, XP, faction,
AA or currency award for completing the quest.

## Player route

1. Complete The Road to Kunark (9840) on this character. Reach level 60.
   Kunark must be open on the server. A level boost alone cannot qualify.
2. Hail the Ancient Chronicler at the East Commonlands tunnel and select
   **Expansion quests** (say `progression`). Verify that **The Road to
   Velious** (9841) appears with four active objectives. You must accept
   the quest before these kills. Previous raid records give no credit.
3. Complete the four objectives in any order. Stay alive, connected and
   within 200 units at death. Pet assistance works. For private Raid credit,
   your character must earn the matching boss record for this run and kill.
   Grind, old instances, GM characters and scripted duplicates do not count.
4. Hail the Chronicler in public East Commonlands after the fourth objective.
   On a storage warning, keep the quest and hail again. Check your history
   after zoning and reconnecting. Velious opens only when the server has also
   released it. The level ceiling remains 60.

| Objective | Zone | Zone ID | NPC | Spawn | Route |
| --- | --- | ---: | ---: | ---: | --- |
| 1. Venril Sathir | Karnor's Castle | 102 | 102112 | 16786 | Public or Raid |
| 2. Trakanon | Old Sebilis | 89 | 89154 | 18439 | Public or Raid |
| 3. Drusella Sathir | Howling Stones (Charasis) | 105 | 105153 | 12465 | Public or Raid |
| 4. Gorenaire | Dreadlands | 86 | 86014 | 12829 | Public |
| 4. Talendor | Skyfire Mountains | 91 | 91093 | 18606 | Public alternative to Gorenaire |
| 5. The Ancient Chronicler | East Commonlands | 22 | 999220 | 3266022 | Public hail |

Objective 4 needs either dragon once. Veeshan's Peak is optional. The route
mirrors the four Classic objectives and final hail. It uses three existing
Kunark Raid finales and one choice of outdoor dragon. There are no changes to
NPC health, powers, spawn rates, loot or encounter tuning.

On December 26 the read-only LocalDev join of `spawn2`, `spawnentry` and
`npc_types` matched all five kill identities, each at version 0, chance 100,
with both expansion intervals unrestricted and no content flags on either
row. The first three agree with `config/kunark-expeditions.json` and the
native expedition catalog. Before activation recheck these identities,
the Chronicler, zone access and disabled spawns on the actual target.

## Pairing and recovery

Use `python -B tools/personal_era_tasks.py --task 9841 --environment local
--output artifacts/velious-journal/local` for a read-only local capture and
guarded SQL package in a fresh directory. The default remains 9840 for
historical Kunark tooling. Use a new target-specific capture before release.
The compiler refuses occupied content or references across eight tables.
The forward migration checks all ten table schemas, engines, triggers and
preimages under a serializable transaction. It adds one task and five
activities only. Never apply the 9840 package to install 9841.

For an authorized installation, close admissions, stop writers, make and
verify a full backup, and run the fresh 9841 forward script once. Verify
all six rows against the afterimage. Pair the rebuilt zone containing
`nightcap_progression.cpp`, `task_client_state.cpp`, the personal policy
and expedition catalogs with `server-mods/plugins/personal_era.pl` and
`server-mods/quests/ecommons/The_Ancient_Chronicler.pl`. Follow the combined
expansion's world, zone, cache and client instructions. The journal itself
uses existing native Task packets and needs no new client files. A quest
reload alone cannot install the native checks.

Rollback SQL is valid only before any reference or player activity and
requires the exact six inserted rows. After progress preserve definitions,
active checkpoints and both completed task histories. Repair forward in
closed maintenance. Never replay uncertain SQL or restore player snapshots.

## Verification

The December 26 read-only LocalDev capture found no rows for 9841 in
either definition table or any of the eight reference tables. All
[20 SQL cases](journal-sql.json) passed in a disposable MariaDB 10.11
container. The rehearsal checked forward and inverse content, replay
refusal, drift, each reference before install and before removal, and an
unrelated 9840 sentinel. The isolated container stopped and its temporary
data was discarded. No active game database was changed.

To repeat, create a fresh MariaDB 10.11 fixture named
`nightcap-velious-journal-rehearsal` with Docker `--rm --network none`
and a 512 MiB tmpfs at `/var/lib/mysql`. Use no ports or host mounts.
The fixture uses local root socket access with no password. Wait for the
final `mariadbd` process and initialized InnoDB before running
`python -B docs/quests/personal-era/rehearse_tasks.py --task 9841 --before
artifacts/velious-journal/local/before.json --output
artifacts/velious-journal/retest.json`. Stop only the new fixture by its
recorded container ID.

Seven task compiler tests, four MSVC persistence tests, 26 Perl dialogue
checks and the extracted native C++20 fixture passed. The Chronicler
script passed the Perl syntax check.

Run `python -B tools/tests/test_personal_era_tasks.py`,
`python -B tools/tests/test_personal_era_persistence.py` and
`perl docs/quests/personal-era/test_dialogue.pl`. Emit the native fixture
with `python -B tools/tests/test_personal_progression_native.py --emit
artifacts/velious-journal/native` and compile and execute its `test.cpp`
with C++20. The fixture exercises the real native function bodies with
controlled collaborators. It cannot establish a linked zone or visible
client behavior.

During owner QA also verify a second character without 9840 remains on the
Kunark route. Check a level 59 Kunark character, a full quest log, a repeat
hail after partial progress, a reconnect between objectives, a Grind kill,
an early hail and a second dragon after the first. Expect no early unlock,
duplicate quest or extra reward. Confirm 9840 still appears in completed
history alongside 9841 and another character on the same account stays
locked. Report the boss, route, character build and gear if a fight blocks
progress. Balance acceptance remains open.
