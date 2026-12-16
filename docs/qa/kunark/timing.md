# Pre-VP gear, timing and class controls

December 16, 2026. Private native tests on the candidate described in
[step.md](step.md). No changes to the game server, encounter definitions,
Classic, custom content or expansion policy. No connected player acceptance.

64 plans × six dragons × five matching seeds (11–15) at level 60 for
1,920 trials. All fights capped at 900 seconds. Timeouts are unresolved
fights. The matrix deliberately repeats controls. Counts describe this
experiment and cannot estimate a live player's kill probability.

## Which Exalted pieces matter?

Warrior/Cleric/Monk, 3,402 native AA points, 800 ms decisions, 20 items,
five Normal augments, nine upgraded items and four qualifying bonuses.
Each row replaces only the specified Polished items with their Exalted
versions. Arms are Donal's vambraces, wrist is Steel Bracer of Law and
primary is Vile Long Sword of Krissuz. See [sources](entry-sources.csv).

| Exalted replacements | Silverwing | Phara Dar | Xygoz | Druushk | Nexona | Hoshkar | Wins / 30 | Raw DPS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| None | 5 | 0 | 0 | 0 | 0 | 5 | 10 | 306 |
| Arms | 5 | 2 | 0 | 0 | 0 | 5 | 12 | 307 |
| Wrist | 4 | 2 | 0 | 2 | 0 | 5 | 13 | 314 |
| Arms, wrist | 5 | 2 | 0 | 2 | 0 | 5 | 14 | 319 |
| Primary | 5 | 3 | 0 | 0 | 0 | 5 | 13 | 322 |
| Arms, primary | 4 | 4 | 0 | 2 | 0 | 5 | 15 | 323 |
| Wrist, primary | 4 | 5 | 0 | 3 | 0 | 5 | 17 | 328 |
| All three | 5 | 5 | 0 | 3 | 0 | 5 | 18 | 333 |

Across the four paired comparisons per slot, primary added 14 net
wins, wrist 12 and arms 6 per 120. Prefer primary and wrist first for
this benchmark. Keep earned gear progression. Small differences between
adjacent rows warrant additional seeds before drawing broader conclusions.

## Where the extra 400 ms goes

The original private controller delayed its next check for a full input
interval even if it had issued no command. The correction rechecks an
idle decision after 200 ms and charges the entire interval on each
attempt, including unsuccessful ones. Movement, loss of control, native
reuse, casts and recovery still gate execution. No queued free action.
See timing-probe.patch against the previous slow_c.cpp probe. Replaying
the old policy also isolates this effect from the pace change.

| Monk trial | Skill requests/min | Skill DPS | Total DPS | Low mana endings | Timeouts | Kills / 30 |
|---|---:|---:|---:|---:|---:|---:|
| Original 800 (tier7) | 48.8 | 240 | 333 | 8 | 0 | 18 |
| Original 1,000 | 38.1 | 191 | 277 | 12 | 2 | 10 |
| Original 1,200 | 31.4 | 162 | 248 | 15 | 6 | 4 |
| Corrected 800 | 49.4 | 244 | 337 | 8 | 0 | 17 |
| Corrected 1,200 | 32.5 | 168 | 254 | 16 | 5 | 4 |

Skill DPS uses the Monk skill subtotal. Rates use summed fight time.
Low mana means under 200 at the end. Under corrected timing, Monk skill
damage explains about 76 of the 83 DPS lost. Healing inputs stayed near
six per minute. Four of the slower timeouts were on Hoshkar and one
on Phara Dar. The simulated deadline matters. Confirm skill cadence and
fight duration with a connected client before changing any coefficients.

## Xygoz and Fortitude

Each comparison pools 20 trials at 800 ms across the four Warrior/Cleric
builds. Original opener at 40% and delayed opener at 65% are paired
controls from step-trials.csv (full and after). The 65% threshold applies
only while silenced. Delayed Evasive waits for the first silence to end
or 60 seconds. It leaves Fortitude available earlier in the encounter.

| Evasive | Rescue | Mean seconds | Fortitude starts | Ended silenced |
|---|---:|---:|---:|---:|
| Pull | 40% | 84.5 | 2 | 18 |
| Pull | 65% | 89.0 | 2 | 18 |
| Delayed | 40% | 111.8 | 20 | 15 |
| Delayed | 65% | 128.0 | 20 | 17 |

The larger gain came from leaving the discipline window open. Even the
best combination lost all 20. Next measure incoming melee during the
silence and when the emergency protection actually expires.

## Nexona and fire resistance

Same four builds and seeds, with direct healing retained. Spell 838
checks fire. Each row covers 20 fights. The original kit with Resist
Fire comes from step-trials.csv. Within each pair, initial max HP and
AC matched. The crafted rings trade other resists and replace Djarn's
ring, so compare them only against each other.

| Setup | Fire resist | Resisted / total checks | Mean seconds |
|---|---:|---:|---:|
| Original, no Resist Fire | 167–195 | 40/437 | 282.3 |
| Original, Resist Fire | 207–235 | 135/455 | 304.7 |
| Jacinth ring, Resist Fire | 207–235 | 134/443 | 289.8 |
| Diamond ring, Resist Fire | 214–242 | 130/425 | 278.7 |

Resist Fire moved the observed rate from 9.2% to 29.7%. The ring swap
moved it from 30.2% to 30.6%. Checks within fights are correlated. All
80 finishes still had acid active. Keep Resist Fire and direct healing.
Test recovery between applications before adding more resistance gear.

## Equal equipment and AA allocation

Each primary class held Cleric/Rogue, shared the same prior wc800 kit
and used Nimble, frontal Backstab and a common healing policy. First
pass used the same candidate order and 3,304 budget. Native spending
varied. A second pass used the intersection of all five purchase sets,
670 ranks costing 2,687 on every build, with corrected idle checks.
Both passes went 0/300. Compare within passes because both AA selection
and idle checks changed. The common rotation excludes unique class
strategies and the intersection deliberately omits class-specific AAs.

| Primary | First spend | Matched mean seconds 800 / 1,200 | Matched DPS 800 / 1,200 |
|---|---:|---:|---:|
| Warrior | 3,304 | 131 / 101 | 164 / 168 |
| Paladin | 2,805 | 92 / 78 | 165 / 185 |
| Shadow Knight | 2,762 | 97 / 78 | 162 / 185 |
| Ranger | 2,735 | 76 / 76 | 164 / 197 |
| Bard | 2,708 | 71 / 73 | 179 / 189 |

These controls cannot rank optimized builds. Next test individual class
tools at equal spend, retaining the shared gear reference. Consider
knight emergency healing and taps, Bard songs and Ranger defensive skills
before adjusting base mitigation.

## Verification

245 victories, 1,650 deaths, 25 timeouts. Silverwing 90, Phara Dar 52,
Xygoz 0, Druushk 29, Nexona 0 and Hoshkar 74. Counts include repeated
controls. With corrected idle checks at 800 ms Warrior/Cleric/Monk won
5, 5, 0, 2, 0, 5 respectively. At 1,200 ms only four Silverwing kills
remained. Of the other three Warrior/Cleric builds under corrected
timing only Magician won once on Silverwing at 800 ms.

See timing-plans.csv for gear and purchases, timing-trials.csv for
each outcome and timing-summary.csv for aggregates. Run
python -B docs/qa/kunark/check_timing.py from the QA checkout.
380 unchanged trials matched prior fields. All 64 checks passed across
11 suites. Slot, class, race, level, lore and socket checks passed.
The two supplemental Mrylokar sources are documented in step.md.
Private probe hashes in order of use were
4b5e0dee1ebf39f9ecd0dc9d84b36b77d9d924d9b04e1673c2e98cfbdd2b6262
and 5bfac71a10cc7f3fd726b0d8371e985f8807973706c2a3eae3847fda5acc5f66.
All 64 fixtures removed. Restored items and cache
dd6bb8c77e0cee832f0084b0557a45f8df8b6f8f797a36ad46c124d98dedb738.
Verified expansion 0, both caps 50, archived raw hashes and both scratch
containers stopped. No release, client pairing or player-facing wiki impact.
