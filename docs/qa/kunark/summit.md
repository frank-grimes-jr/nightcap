# Kunark release rehearsal and combat trials Ã‚Â· December 16

**Hold global activation.** This study runs on 52f580147 with a private
combat probe. Main 708980675 has separate changes. Neither snapshot
accepts a Kunark release through tools/personal_era_policy.py. The
Classic check passes. Era 1 at 60 fails and validation explicitly
rejects setting release_ready alone. Keep era.json unchanged.

## Path to the first clear

Warrior / Cleric / Monk at level 60 spent 3,402 points. Each row pools
five seeds per dragon and speed. The last four rows use Trakanon's
Heartscale in the second chest socket. They need no VP trophy.

| Ascended pieces | 800 ms wins / 30 | 1200 ms wins / 30 | Xygoz / 10 | Nexona / 10 |
|---|---:|---:|---:|---:|
| 0 without trophy | 19 | 10 | 0 | 0 |
| 7 | 23 | 20 | 1 | 2 |
| 10 | 30 | 29 | 10 | 9 |
| 12 | 30 | 30 | 10 | 10 |
| 20 ceiling | 30 | 30 | 10 | 10 |

The seven slots are 2, 7, 9, 13, 17, 18 and 19. Ten adds the shawl,
shield and Brain of Cazic-Thule (6, 14, 11). Twelve adds 8 and 10.
Use the ten-piece setup for connected tests. The count alone does
not predict success. This is a fixed sequence of upgrades on one
build, with fresh resources per pull. No estimate of time to farm
or statistical guarantee. The 20-piece ceiling is a stress case.
The summit plans with Ward require Hoshkar loot. Treat those as
repeat kills for Hoshkar. Mercy requires Silverwing. The pre-prefixed
plans substitute the Heartscale. Neither direct Phara Dar pulls nor
the initial door packets prove traversal after five guardians within
12 hours.

## Class sustain

A separate shared shield and Rogue comparison uses 2,378 points,
five augments and 900 seconds. Do not compare its win rate directly
with the Monk progression series at 1,800 seconds.

* Paladin / Cleric / Rogue averaged 81 seconds. Swapping to Blessing
  of Life produced 391 procs for 230,860 effective HP and raised mean
  survival to 109 seconds. Neither won. Keep the free Lay on Hands
  chain separate from the paid budget.
* Shadow Knight / Cleric / Rogue with the delayed defensive averaged
  90 vs 82 seconds. Drain Soul restored 457,783 of 738,955 requested
  HP vs 383,232 of 630,052. Higher total recovery cost more mana.
* Bard dual-song overlap registered 4,058 samples. The pinned
  kit input sets duet23 only on the duet pair. Psalm recorded 50
  starts vs zero for Bard. Twelve paired Bard and two Knight results
  shared raw hashes across arms. Treat these as identical outcomes,
  with no independent benefit inferred. Ranger thorns
  increased aggregate DPS from 211 to 243 while mean survival fell
  from 58 to 55 seconds. Recovery here means any positive healing within ten seconds and
  can be censored by death. Warrior recovered after 23 of 23 measured
  Fortitude ends but still lost every fight.
* The five Shaman variants won eight of 300, all on Silverwing
  (Paladin three, Ranger and Shadow Knight two each, Warrior one).
  Warrior recovered after nine of 16 Fortitude ends. The kits change
  multiple inputs, including slow and pets. No isolated credit to slow.

## Reproduction and evidence

Use summit-plans.csv for equipment IDs, paid and free rank receipts,
preparation and input policies. The control field records template
lineage, including cross-class templates. Only compare like inputs.
summit-probe.patch records the diagnostic changes relative to recovery.
Native probe SHA-256 1473842659df730cad728adc2d08475c7c1dbdeb991b771d78f42c0bf560e24c.
Seeds 11Ã¢â‚¬â€œ15, six dragons, 66 plans, 1,980 unique pulls. Run
`python -B docs/qa/kunark/check_summit.py` to recompute the summary
from summit-trials.csv. The skill verifier found zero missing pulls.
Private proof hashes, exact inputs and session logs stay local in
round23. Independent offline review matched 935 wins and 1,045 deaths.
This verifies totals and costs. Full database equality was not independently hashed.
The offline suite passed 100 tests and eight standalone checks.

## Connected and quest scope

Three level 60 non-GM profiles loaded and camped on the isolated
realm. The VP profile received doors 56 and 57 closed. These characters
already held task 9840. A disposable private database copy then ran
two connected clients with a staged corpse in Timorous Deep and its
owner in East Commonlands. Cleric click 5532 was accepted. Click
805532 was declined and retried on the same corpse. Each acceptance
moved the owner from zone 22 to 84, awarded exactly 9,600 of 10,000
XP and marked the corpse rezzed with zero remaining XP. Decline left
the owner in 22 with unchanged XP and all 10,000 still on the corpse.
The probe answered only the matching resurrection request. These are
protocol tests with synthetic corpses, separate from owner play,
death, expiry and duplicate-packet tests.

17 Kunark unit tests passed. Private interpreter checks passed for epic
handlers, earned quests, Rile, Charasis, VP entrance and the guardian
seal. Handler coverage does not certify all 16 epic chains in play.
The realm and measurement build are distinct. No claim that the
connected realm carried the temporary item overlay.

## Release gates in order

1. Reconcile the integrated branch with this candidate. Run
   `python -B docs/qa/kunark/summit_inventory.py` and compare the
   JSON with summit-inventory.json. Exit values inside the JSON are
   the policy results. The inventory covers selected QA inputs only.
   Review the level 51Ã¢â‚¬â€œ60 spell and AA manifest and retain the locked
   character baseline. Never bypass the validator or remove QA guards.
2. Package matched world, zone, quests, client data and guarded forward
   and reverse migrations for an integrated staging clone. The private
   Peak SQL explicitly requires the QA world. Rehearse cache generation
   and rollback including progression, earned, pacing and the temporary
   304 + 4 + 323 updates before treating the results as portable.
3. Use fresh locked and eligible characters. Confirm task journal
   credit, reconnect persistence, zones, levels, spells and AA gates
   for all classes. Check earned rewards and complete epic routes.
   Enter from Skyfire, defeat the five guardians in one seal window,
   check both doors before and after and verify Phara Dar loot. Repeat
   at slower input with a second build. Check cooldowns between pulls.
4. Review in-game acceptance and obtain release approval before any
   global unlock. No shared deployment, changes to Classic, bosses,
   custom content, public wiki, client distribution or reload.

Cleanup verified 66 fixture IDs cleared, the three item layers reversed,
the original cache restored (SHA-256 dd6bb8c77e0cee832f0084b0557a45f8df8b6f8f797a36ad46c124d98dedb738),
scratch expansion 0 and both caps 50. Workers stopped, temporary
resurrection copy removed, private realm stopped and probe source and
executable restored. No live production inspection is implied. Wiki refresh reported
pre-existing drift since October 24. No public ledger change.
