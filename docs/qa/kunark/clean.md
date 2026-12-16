# Fresh Classic migration check Â· December 16

This follows the [seeded game rehearsal](rehearsal.md). A second database
on an isolated container with networking disabled used Classic LocalDev
content. This used 18 content tables, 12 empty schemas, a synthetic
Nightcap Kunark QA identity, private expansion 1, both caps 60, and loot
multiplier 4. Public VP saved values were modeled from the read-only
production observation. No player data or login profiles were imported.
The content source was LocalDev. This was not a production snapshot.

**Superseded for installation.** This nine-stage control intentionally
remains available for comparison. It omitted the previously tested
combat changes. Use [the full rehearsal](earned-run.md) and cold_install.py
for the candidate. The alternative fresh_classic inputs below do not
apply after the combat migration.

## Historical order for the isolated cold test

1. Confirm zero characters, no saved VP spawns, events or timers,
   dormant defaults and a matched untouched public pair. Freeze the
   database before applying anything. Keep the dump outside version control.
2. Apply the epic migration. Verify the ordinary gear migration refuses
   the two saved rows. Create an empty rc24_saved with the same schema as
   spawn_condition_values. Use saved_peak.stage(host) on the empty
   private fixture to retain just the two public settings. Keep the game
   stopped throughout. Unexpected extra instances or changed values block.
3. Use the reviewed private host in the same session as each migration.
   Run QA gear, QA Peak, progression, earned, pacing, continuity,
   vambraces, then ladder. Use continuity.render(host, commit=True,
   fresh_classic=True) and ladder.sql(fresh_classic=True) only on
   the matching Classic input. Earlier QA baselines keep the default.
4. Use saved_peak.stage(host, restore=True) to repopulate both public
   values from the held pair only after the new defaults are confirmed.
   Recheck every table, regenerate caches with matched binaries and run
   entry controls before any admission. A shared installer must combine
   this change with its approved rollback. Never remove private host
   guards or use this helper on a live realm.

## Differences that changed the rehearsal

The existing QA database had inactive focus 2341 on six upgraded Crowns
of Rile and Vibrating Gauntlets of Infuse. The fresh import had -1.
Keep the original inactive value with focus type zero. Only the third
socket changes on those six. A different initial value fails closed.

The previous ladder matched only 86 of 323 updates, so its guard wrote
zero rows. The fresh input had lower HP, mana, healing, spell damage or
attack on 237 upgraded definitions. The pinned ladder-classic.csv
retains those starting values for the inverse. Both paths converge on
the same reviewed targets for all 324 definitions, including the one
unchanged item. There are no new class or slot changes and no stat
reductions. A repeat updated zero. Reverse restored all starting rows.
Reapplication matched the reviewed targets again.

These content checks do not demonstrate a complete Classic character
transition, continuous raid clear, post-play reverse migration, legal
acquisition of every reward or owner client acceptance. No shared
activation, gameplay reload, client change or public wiki release.

## Results

A complete pre-play dump restored into a separate schema. An atomic
table rename returned the fixture to that state. All 30 source table
checksums matched. The nine-stage replay then matched the first
complete installation across all 30 tables. Both changed saved-state
values and additional instances were refused. The final result had
16 epic journals, nine trophies and 1/0 for both VP condition pairs.
The updated offline suite passed 102 tests and eight standalone checks.
The original production-only readiness finding remains. Use a
target-specific installer with guarded saved values and admission
closed. No shared deployment or global unlock.

After the full replay, independent review confirmed all 30 replay
checksums. The full rollback comparison is a controller report.
A follow-up guard requires an empty holding table before staging and
exactly two held rows before restore. Run python -B docs/qa/kunark/check_saved_peak.py
with local mariadb:10.11 available. The disposable network-isolated
test refused a stale held row, extra instance, changed value and extra
held row on restore. The valid pair switched to 1/0 and both saved
and holding table checksums matched after reversal. This focused test
covers the additional guards separately from the earlier full replay.
