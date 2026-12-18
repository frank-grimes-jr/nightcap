# The public Hole in Kunark

December 18, 2026. Test candidate based on d58087480. Requires the paired zone build, the [Fiery Defender prerequisite](../fiery-defender/README.md) and [six NPC profiles](../../../server-mods/sql/2026-12-18-kunark-hole.sql). No shared installation, publication or player acceptance is recorded here.

## What players will find

Use in-game `/loc` order (Y, X, Z). The [manifest](points.tsv) lists every home, alternative NPC, percent, heading, grid, base seconds, variance and reference position. Public zone 39, instance 0, version 0 uses 369 populated locations and four retained services or quest NPCs at expansion settings 1 through 5. The original population remains in place for private runs, Classic and the revamp starting at 6. This does not change personal progression gates.

| Camp | Public location | Check |
| --- | --- | --- |
| Instance Keeper and waypoint | 624, -1050, -79 and 640, -1050, -80 | Enter a private run and verify the waypoint still works. |
| Ratman guard | 372, -87, -214 | Dusty Tome. Slizik and a ratman warrior can take this spot. |
| Caradon | 421, -188, -214 | Give a Cell Key from the bank mimics. Verify the Kyrenna encounter. |
| Polzin Mrid | 216, -62, -346 | Check the Enchanter dialogue and trade. |
| Jaeil the Wretched | 238, 873, -469 | Hand-in spawns Jaeil the Insane at the speaker. |
| Urwenae the Cold | 759, 499, -569 | Confirm the correct upper floor. |
| Ghost of Kindle | 952, 424, -573 | East tower. Check Essence of a Ghost. |
| High Scale Kirn | 903, 525, -570 | Give 1671 to 39161. Only this step summons combat NPC 39083 for the Engraved Ring. |
| Ghost of Glohnor | Eight fallen Erudite homes, including 762, 450, -654 | Trade 14377. Verify Mummy of Glohnor 39165 at 819, 464, -678. |
| Keeper of the Tombs | 803, 567, -670 | One Keeper. Check Tainted Darksteel Sword and the [rest of the Paladin route](../fiery-defender/README.md). Retseth can now appear near the old Keeper location. |
| Dartain the Lost | 851, 514, -680 | Check the graveyard floor and line of sight. |
| Nortlav the Scalekeeper | 676, 102, -906 | One fight with a chance at Red Dragon Scales. No separate Echo spawns. |
| Master Yael | 733, 210, -893 | One public spawn 9310000, NPC 39138. Verify task 9840 and the existing Sliver reward. |

The [TAKP group index](https://allaclone.takproject.net/zone.php?mode=spawngroups&name=hole) supplies pre-revamp home coordinates and possible names. We matched all 369 named sets at their reference coordinates before terrain corrections. The one anonymous, invisible, one-HP marker has no mapped Nightcap quest. The original [audit](../fiery-defender/AUDIT.md) contains input hashes and the pre-change findings. [EQ Atlas](https://www.allakabor.com/eqatlas/holemap.html) and the [P99 guide](https://wiki.project1999.com/Hole) corroborate camp landmarks. For Kirn we used the tower supported by the [Shaman epic route](https://wiki.project1999.com/Shaman_Epic) and TAKP. The [NPC page](https://wiki.project1999.com/High_Scale_Kirn) has a conflicting location. This is a reconstruction. The sources do not prove exact launch-era facings, patrols, probabilities or stats.

The extra four homes are Instance Keeper, waypoint, Lost Spirit and Julei Direaxe. Keep the deployed Hole quest scripts and scripted summons. Do not give combat Kirn, Kyrenna, the Mummy or hostile Jaeil independent homes. The public layout removes later constructs, gargoyles, spirits and duplicate Echo camps. The bank gets three mimics with the existing Cell Key table. The tower gets 27 revenant homes with necromancer spells. Its wanderers keep Shadow Knight spells. The elemental camps include 48 possible crusader homes.

## Mechanics and balance

* [Zone loader](../../../server-mods/code/zone/spawn2.cpp) builds 41 local groups from the [generated catalog](../../../server-mods/code/zone/kunark_hole_data.h). [Policy](../../../server-mods/code/zone/kunark_hole.h) projects 367 points, retires 151 and leaves six unchanged, including the previously fixed Keeper and Yael. Unknown IDs are untouched. No shared spawn or loot table edits. This protects the 102 rows outside the zone sharing groups. Native group rolls, spawn limits, XP, faction, quest scripts, rewards and encounter credit still run. Database-only tools will show the underlying population.
* [Resume](../../../server-mods/code/zone/zone_save_state.cpp) applies the same locations to fresh, partial and missing-point loads. It ignores retired static rows and incompatible occupants in memory. Backfill rolls a fresh NPC on the original timer. Compatible occupants retain their health, buffs and rolled loot. Old homes migrate once. Later saves preserve movement. Corpses, quest summons, zone variables and private checkpoints are excluded. When leaving the era, synthetic groups are discarded in memory before backfill.
* The [balance comparison](balance.json) weights each possible spawn by its probability. It excludes the four exceptions and level-one props from combat averages. Mean HP goes from 8,251 to 6,816 and mean maximum hit from 161 to 154. Expected spell-list users rise from about 92 to 175. Expected level 55+ occupants fall from about 81 to 10 with the removal of post-revamp mobs. The public zone has fewer pulls and more potential casters. These are static measures. They do not predict clear time, healing, resists or pet contribution.
* Preserve existing Nightcap profiles for named fights and most ordinary mobs. Keep a 1,200-second ordinary cycle. Yael retains 259,200 seconds with 43,200 variance, Keeper 172,800 with 34,560 and Jaeil 23,400 with 2,340. Point 15711 now has zero public variance. Bound its wrapped legacy trash timer to one normal cycle in memory.
* Shadow Knight adjustments preserve access at historical camps. Caradon at 100% every 2,400 seconds matches the old 50% per 1,200 seconds. Eight 10% Glohnor rolls yield 2.40 expected appearances per hour against 2.46 with the old two camps. The [guard](https://wiki.project1999.com/A_ratman_guard) gets 80% every 480 seconds. Each fresh public guard has one Dusty Tome. If the existing 35% loot roll misses, add 14382 once. Skip resumed NPCs, alternate rolls and private runs. This yields 6.00 expected tomes per hour versus 6.17 across three old guaranteed guards without adding extra guard XP. Each bank mimic retains the 25% key table. Rates assume instant kills and continuous clearing.
* The original Nortlav template has no loot. Public 39205 uses the existing Echo combat and loot profile with Nortlav's living appearance. The longest of the two Echo timers carries over. One camp every 9,000 seconds with 32 seconds of variance preserves the aggregate of two five-hour camps at 0.40 fights per hour. The 35% scale roll still gives 0.14 expected successes per hour. This changes the spacing of opportunities. Other scale sources stay unchanged.
* The four patrols with a compatible moving home within eight units retain grids 11, 15, 18 and 34. Other homes are static. Historical patrol routes are unverified. All 373 homes and 115 waypoints passed the [native floor and clearance screen](keeper-geometry.json). Five initial height flags and three local path issues were resolved. The final horizontal adjustments are at 15992, 16068, 21788 and the previously corrected Keeper. [Short round trips](paths.json) passed in both directions at 24 key homes, including all corrected points. Locations are within six units of the index. Check doors, pulls, large models and tower transitions in game.

## Installation and recovery

1. Gate public access and unload the zone through the supported mechanism. Never kill a supervised zone worker. Take a fresh database backup and preserve the old binaries, configuration, scripts, timers and all saves. Re-export [homes](../fiery-defender/points.sql) and [grids](../fiery-defender/grids.sql) and review drift against the audit. Check instance-zero timers, disables and saved occupants separately. Confirm the 524 eligible source homes and original groups, including the five private objectives.
2. Follow the Fiery Defender runbook once. Require Keeper 16075 at world XYZ 567,803,-670. In a fresh MariaDB session set `SET @hole_action='apply';` and source `server-mods/sql/2026-12-18-kunark-hole.sql`. This adds only 39200–39205. Keep 9320000–9320040 free for runtime groups. No client binary, rule, spell or item change. Rebuild the matching zone with all three headers and both changed sources. Start fresh zone workers with the paired data and verify missing-profile errors are absent. Quest reload alone cannot install this change.
3. Check instance zero at expansion 1. Verify the table above. Compare restart, group reload, suspended pulls, active timers, expired placeholders, corpse contents and the next respawn. No old camp should reappear. Do not force-reset a boss or clear the whole state cache. LocalDev was at expansion 0 during capture. Use a separate Kunark fixture for visibility tests.
4. Before reopening or saving the new population, roll back with the prior zone binary and `SET @hole_action='undo';` followed by the same SQL in a fresh session. Undo the Keeper migration separately only if reverting Fiery Defender too. Once new states exist, stop and reconcile affected instance-zero rows and timers from backup before undo. Preserve unrelated progression, corpses, dynamic spawns and private saves. Do not overwrite a played realm with a previous snapshot.

## Remaining player checks

* In both new and resumed Raid and Grind runs, check the five original locations below. Verify single objective credit, checkpoint reload, no second copy, no Yael or public progression credit. Confirm Raid deaths persist, Irslak waits for four kills and Grind allows normal timed respawn. Confirm the same private rewards, XP, lockouts and completion journal.
* In public, compare level-appropriate melee, pet and caster builds on matched gear, earned AA and buffs. Record incoming melee and spell damage, time per pull, mana, pet share, adds and recovery at the entrance, golem halls and tower. Check the four patrols, vertical aggro, one Tome per guard before and after suspend, and scale supply before signing off. Verify a pre-Kunark character still gets the intended public Yael credit and no credit from instances.

| Private objective | Spawn / NPC | Approximate /loc |
| --- | --- | --- |
| Stonesoul the Unmoving | 15787 / 39132 | -120, 65, -347 |
| Ikurenm the Sly | 15836 / 39037 | 398, -203, -109 |
| Tzitzi the Crazed | 15730 / 39006 | -195, 214, -294 |
| Commander Yarik | 15747 / 39141 | 641, 535, -657 |
| Irslak the Wretched | 15935 / 39162 | 879, 525, -570 |

## Evidence and reproduction

* Run `python -B tools/kunark_hole.py` for the generated header. Use `tools/kunark_hole_balance.py AUDIT_INPUT PROFILES.tsv` for the independent name match and opportunity calculation. Supply the December 18 inputs and the profile columns documented in that tool. Run `tools/hole_terrain.py AUDIT_INPUT/grids.tsv docs/quests/kunark-hole` and `tools/kunark_hole_nav.py` on the retained matching collision and navigation fixture.
* The isolated QA builder recompiled spawn2.cpp and zone_save_state.cpp against the matching December 18 retained sources and linked zone SHA-256 `3b68c8a841541c3eee2633c082145ebf896a001e0c1134b92e499582f00e20f1`. No unresolved shared libraries. The isolated startup reached the expected missing-configuration exit. This is build evidence only.
* `tools/tests/rehearse_kunark_hole.py FIXTURES` uses a disposable no-network MariaDB 10.11 container, schema.sql and four content-only files named after npc_types, spawn2, spawngroup and spawnentry. Both migrations, collision, replay, edited profiles, saved-state rejection and exact row rollback passed. Never supply character data. The 33 tests covered test_kunark_hole, test_dungeon_lifecycle, test_classic_dungeon_private, test_fiery_defender, test_paladin_quest_rewards, test_master_yael, test_kunark_epics, test_personal_progression_native and test_kunark_expeditions.
* Run `tools/kunark_hole_guide.py --wiki PRIVATE_WIKI --maps MAP_ROOT NEW_DIRECTORY` on the private guide with the Paladin and travel edits staged. Both optional map themes replace public markers only. No client files installed. The 654-page build changed Travel, Home, Features, Dungeon modes, Kunark epics, Recent changes and search compared with the combined travel candidate. The five Node suites passed. The same three global language tests fail on existing Combat and equipment copy. No new flagged terms or catalog, item, command, release or standalone zone page changes. Keep test labels and the outstanding source review intact. Rebase before publication.
