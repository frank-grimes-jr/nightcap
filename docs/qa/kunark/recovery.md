# Kunark sustain and defensive recovery

December 16, 2026. Isolated native QA on 6555efcf1. No player-facing
change, shared server operation, gameplay tuning, client change or wiki
publication. Boss difficulty, Classic and custom content remain unchanged.
Kunark remains globally disabled. Connected validation is outstanding.

## Decision

Keep the full Monk rotation and current defensive options. For connected
testing, try a Shadow Knight Drain Soul threshold of 95% HP and a Monk
build that conserves mana below 1,800. Neither warrants a server change.
The strongest repeatable result was less overhealing. No shared-kit
Paladin or Shadow Knight plan killed a dragon. The seeds test execution
variation with fixed gear. They do not measure player success rates.

## Prolonged healing

Warrior/Cleric/Monk, 3,402 of 3,402 legal points. The long control used
the previous extend policy and a 30-minute ceiling. The save policy
lowered the ordinary heal trigger from 65% to 55% only below 1,800 mana,
preserving emergency heals and adaptive Divine Light. Each cell gives
kills out of ten. Six dragons, independent pulls, same seeds per pair.

| Dragon | 800 ms control | 800 ms save | 1,200 ms control | 1,200 ms save |
|---|---:|---:|---:|---:|
| Silverwing | 10 | 10 | 8 | 10 |
| Phara Dar | 10 | 10 | 3 | 2 |
| Xygoz | 0 | 0 | 0 | 0 |
| Druushk | 3 | 5 | 0 | 0 |
| Nexona | 0 | 0 | 0 | 0 |
| Hoshkar | 10 | 10 | 5 | 6 |
| Total | 33 | 35 | 16 | 18 |

Five paired losses became wins and one win became a loss. Seeds 11–15
went 25 to 29 wins and the new 16–20 batch tied at 24 each. Finishes
below 200 mana fell from 52 to 44 of 120, including 35 to 28 at 1,200 ms.
Eleven control and fifteen save fights continued beyond 900 seconds.
None timed out. The lower threshold is worth testing in a real hotbar
rotation. Its kill advantage did not replicate.

## Drain Soul

Shadow Knight/Cleric/Rogue used a 1,800 mana reserve with Backstab,
direct-heal priority and native spell recovery retained. The threshold
limits when a cast can start. It does not promise a heal at the same HP.
The 120 fights per row include both paces and both seed batches.

| Trigger | Paid casts | Hits | Zero healing hits | Effective / requested HP | HP per mana | DPS | Mean seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unrestricted by HP | 761 | 803 | 315 | 584,639 / 1,687,801 | 4.22 | 254 | 89 |
| Below 95% | 567 | 606 | 18 | 790,083 / 1,254,182 | 7.66 | 228 | 100 |
| Below 85% | 437 | 462 | 5 | 663,893 / 908,493 | 8.35 | 206 | 103 |

95% retained the most total healing at about 63% efficiency versus 35%
without the trigger. At 85%, efficiency reached 73%, but damage fell
further. Mean duration alone hides the damage tradeoff. Mean boss HP
remaining at death was 142,652, 143,260 and 145,070 respectively.
The probe now logs actual missing HP, requested and restored HP for spell
447 at the native lifetap site. Counts and amounts reconciled to matching
damage and healing ledger timestamps in every fight. Multiple hits per
cast are possible. The old missing-HP sentinel of -1 is superseded.

## Paladin and defensive windows

Paladin/Cleric/Rogue and Shadow Knight/Cleric/Rogue used the shared
20-slot kit, five augments and 2,687 of 2,687 legal points. Compare
within builds. The Monk benchmark has more gear and AA power. Both
Paladin changes are separate comparisons to the original opener.

| Policy | Lay on Hands starts / attempts | Immediate HP | Mean seconds at 800 / 1,200 ms |
|---|---:|---:|---:|
| Nimble on pull, hands below 38% | 98 / 115 | 455,964 | 105 / 94 |
| Hands below 55% | 106 / 120 | 399,107 | 89 / 95 |
| Nimble at 75%, hands below 38% | 96 / 110 | 456,104 | 101 / 120 |

Earlier Lay on Hands wasted healing potential. Delayed Nimble improved
slower survival in both batches, with a small cost at the faster pace
across both batches combined. Keep it as a slower-play option. Each
trial begins with fresh timers, so repeated live availability of Lay
on Hands is outside this test.

For the Monk benchmark, the following diagnostics used seeds 11–15
only. Starting Fortitude at 55% instead of 40% reduced kills from 25
to 23 across both speeds. Holding Evasive for silence on Xygoz lowered
mean time from 146 to 121 seconds and did not reduce silenced deaths
(8/10). On Nexona raising the Divine Light mana floor from 1,200 to
3,000 reduced mean time from 340 to 315 seconds while increasing boss
HP remaining. A fixed 55% ordinary heal threshold on the four dragons
without adaptive healing gained Druushk wins but lost Phara Dar wins.
Avoid universal changes based on these small comparisons.

Across all ten seeds, 14/20 Xygoz controls ended silenced. Only two
of five observed Fortitude expirations had a positive healing event
within ten seconds. All 20 Nexona controls ended under acid, with 16
under 200 mana despite 17 of 19 expirations followed by healing.
Recovery counts include any positive HealDamage event and can be
truncated by death. Buff boundaries use roughly half-second samples.
Check actual silence windows and healing inputs in connected play.

## Evidence

* [All plans](recovery-all.csv), [primary trials](recovery-trials.csv)
  and [repeat trials](recovery-repeat-trials.csv). Primary 24 plans ×
  six bosses × seeds 11–15. Repeat 16 selected plans × six × 16–20.
  Results were 154 kills and 566 deaths, then 48 kills and 432 deaths.
  No remaining keys. The 900-second bound applies to the shared kits.
* [Primary plans](recovery-plans.csv) and [repeat plans](recovery-repeat-plans.csv)
  reference [windows](windows.md). Identical role equipment, legal
  rank order, costs and pacing were preserved. No unspent points.
  The 180 control fights reproduced previous common measurements except
  for runner labels and the newly measured missing HP. No altered access,
  NPC, AA, item or spell definition was carried into the shared game.
* See recovery-probe.patch against private study_c.cpp, role_attack.cpp
  and fixed21.py. Run python -B docs/qa/kunark/check_recovery.py and the
  Kunark QA skill audit. Use plan and verify with the corresponding CSVs,
  adding --seeds 16 17 18 19 20 for the repeat. 93 checks and eight
  standalone checks passed. Historical combined and raid_trials export
  jobs were outside this pass.
* Local round22 retains the ledger, cases, flags, parser, receipts and
  proof digests. Probe SHA-256
  4734565c099a1f8b1d59a64cc36de2444ca8428af74d193ae2ff232055cd3ae5.
  Unrelated untracked aa-parity, epics and kunark directories excluded.
  All 1,200 compressed traces verified against originals. Removed 24
  owned fixtures. Restored 323, four and 304 scratch item changes,
  then the original cache
  dd6bb8c77e0cee832f0084b0557a45f8df8b6f8f797a36ad46c124d98dedb738.
  Both measurement workers stopped. Local expansion 0 and both caps 50.

Independent offline review passed coverage, pace, purchases, control
fields and result counts. It rejected a repeatable win gain for save.
It did not independently replay the raw events, inspect the running
probe, verify worker ownership or reproduce the full restoration.
The director checked the baseline cache against windows.md before
writes. AA legality was reviewed separately using the frozen catalog.
No connected play or live release was verified.
