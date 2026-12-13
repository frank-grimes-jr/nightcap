# Epic 1.0 validation • December 13, 2026

The first test merge e808b105c had a sequencing defect. Use the corrected migration from this revision on a fresh clone. No shared install occurred. The migration rejects replay. A private copy already using the first revision should be recreated from its clean fixture. Both shared ruleset 1 reads returned CurrentExpansion 0, MaxLevel 50 and RecordCompletedTasks true.

## Completion coverage

The upstream GetActiveElements selector treats all-zero steps as sequential. The first regression failed because only one paired objective was active. Reusing step 1 for both objectives makes each pair simultaneous. The native selector now completes all 16 definitions, including either order for both pairs. One award leaves each pair incomplete. The script, grant, activity selection and database checks run separately.

- 61 regression tests, 30 Lua hand-in cases, 117 Perl assertions and 34 forge assertions passed. Includes locked and partial hand-ins, native delivery failures, held-class gates and the Paladin exception. The Warrior path checks the original recipe, both code gates and the award mapping. Actual combine packets remain open.
- Disposable MariaDB migration, rollback on drift, collision and replay rejection passed. All eight checks in verify.sql returned zero. Quest data contains 16 journals and 18 objectives. No live player data was used.
- [In-game QA by class, zone, NPC and expected reward](README.md) remains required. No connected playthrough, full-cursor failure test, journal persistence after reconnect or linked candidate server boot. Follow the paired release and recovery procedure there. Wiki impact reviewed. No public change for a Git test candidate.

## Combat

[Class results](combat.csv) compare original epic items with the dedicated Ascended rewards. The Warrior split pair is an extra configuration. Models used level 50 Warrior/Cleric plus the reward class, with Wizard third for the Warrior and Cleric cases. All used the same compatible subset of pre-raid Ascended equipment, no augments, empty weapon slots for Monk and both items for paired sets. A native equip check ran for every item. All budgeted builds spent 200 points via the retained diagnostic catalog. Zero-AA controls spent zero.

A private copy of the December 5 native balance harness used its existing Nagafen AI (32040), 120-second limit, Greater Healing and autoattacks without specials. Only the Wizard profile used the nuke controller. The harness admission check was extended to these synthetic Warrior/Cleric profiles. The six new profiles were copied from their Ascended sources in a private item cache with migrated IDs and stats. Read-only checks compared 55 public definitions on both servers. Five retained profiles needed current HP and mana in that copy. All affected cases were rerun. This harness tests the item changes against retained combat code. It cannot establish current Kunark encounter, pet, click, song, backstab or optimized rotation balance.

Each arm used seeds 1–3, extended to 12 for the 200-point Warrior, Cleric, Paladin and Wizard comparisons to check large changes or apparent reversals. DPS uses player-attributed top-level target HP losses per elapsed second. Effective healing depends on incoming damage. Separate 10,000-sample spell probes measure Greater Healing, Light Healing and, for Wizard, Ice Comet. Do not compare the Wizard controller to melee to rank classes.

| AA spent | Encounters per arm | Original deaths | Ascended deaths | Boss kills across both arms |
|---|---:|---:|---:|---:|
| 0 | 51 | 11 | 7 | 0 |
| 200 | 87 | 17 | 4 | 0 |

At 200 points the Cleric weapon increased melee DPS from 18.5 to 31.3 and average Greater Healing from 1,649.5 to 1,855.7. Warrior went from 23.9 to 39.0 DPS. Paladin and Wizard initially appeared to lose DPS over three runs. Twelve runs instead showed 52.3 to 54.4 and 133.6 to 154.9. Wizard still died in three of twelve Ascended cases. Prioritize Cleric sustain, Warrior split versus joined and Beastlord with pet in released-era QA. The sample is too small for tuning or release approval. No combat values changed.

Recompute with Python using analyze.py and the private artifacts/epics/qa/results directory. The retained diagnostic binary SHA-256 is 7f66c81ecef04bd094739e3d800f6b8e1344e838de8f25e6152a8bae65b161b7 and final private item cache is 4fbaabc107de4589aa833878236686c5803e18531e00e1ced52a188840e3040a. No live cache replacement or client changes.
