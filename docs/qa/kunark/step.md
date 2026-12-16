# Kunark equipment progression and defensive timing

December 16, 2026. Private native QA. Keep the candidate unchanged.
The strongest result was an equipment threshold, followed by sensitivity
to input timing. The confirmed correction belongs in the QA rotation.

## Comparison design

47 plans x six dragons x seeds 11 through 15 = 1,410 fights at level 60,
with a 900 second limit. 100 kills, 1,300 deaths and 10 timeouts. These
include repeated controls and alternative rotations. Do not use the pooled
count as a player win probability. Shared action intervals of 800 and
1,200 ms include native casts, recovery and ability timers. Neither
simulates a connected player's movement or network conditions.

Each row below covers five trials per dragon with nine pre-VP upgrades
and five Normal augments. Warrior and Cleric occupy the first two slots.
The [prior kits](scale.md) hold role-specific equipment and purchases
fixed across timing changes. Legal spend was 3,304 for Rogue and 3,402
for each other third class. The matched comparisons below equalize spend.

| Third class and interval | Silverwing | Phara Dar | Xygoz | Druushk | Nexona | Hoshkar |
|---|---:|---:|---:|---:|---:|---:|
| Monk 800 | 5 | 5 | 0 | 3 | 0 | 5 |
| Monk 1,200 | 4 | 0 | 0 | 0 | 0 | 0 |
| Magician 800 | 2 | 0 | 0 | 0 | 0 | 0 |
| Magician 1,200 | 1 | 0 | 0 | 0 | 0 | 0 |
| Necromancer 800 | 1 | 0 | 0 | 0 | 0 | 0 |
| Necromancer 1,200 and Rogue at either speed (each) | 0 | 0 | 0 | 0 | 0 | 0 |

## 1. Equipment and class armor

At 800 ms the experimental point for at least three reviewed Normal
pieces with fewer than four upgrades counted raised mean duration from
196 to 213 seconds for Normal and 249 to 278 for the class helm and
arms step. All four groups went 0/120. Controls come from scale-trials.csv.
Nine Polished pieces yielded 10/120, all Monk on Silverwing and Hoshkar.
Restoring three Exalted pieces gave 21/120 at the same four qualifying
points. Retain the earned bonuses and skip the extra Normal point.
Test intermediate combinations of the three Exalted slots for marginal
value before revising item stats.

## 2. Xygoz

Opening Evasive immediately averaged 85 seconds across 20 fights.
Waiting for silence averaged 91. Waiting until the first silence cleared
averaged 128. Both delayed plans had a 60 second maximum hold and raised
Fortitude's rescue threshold from 40% to 65% during silence. These are
combined interventions. Fortitude started 2, 10 and 20 times respectively.
In the last group Evasive started only 15 times. All groups lost.
Next isolate the rescue threshold with the opener held constant.

## 3. Nexona

Spell 838 checks fire at -150 and has no ordinary disease or poison
counters. Recorded fire resistance ranged from 207 to 235. Baseline had
135 resisted and 320 delivered acid events. Acid was active at the end
of all 60 fights across these three groups. Replacing Divine Light with
Celestial Elixir (after) or Celestial Healing (during) during this test
reduced mean duration from 305 seconds to 278 and 239 respectively.
They recorded 50 and 38 paid casts from 53 and 45 starts. The controller
required acid, at least 65% HP, no duplicate buff and 900 mana in reserve.
Low-mana endings fell from 12/20 to 7/20 in both alternatives, with
shorter exposure. Neither won. Preserve the direct heal. Test fire resist
swaps at matched HP and AC with the direct heal retained.

## 4. Frontal Backstab

Warrior/Cleric/Rogue using Evasive made 1,411 native checks, 903 full
frontal and 508 minimum frontal, zero rear. All Backstab damage matched
a decision timestamp. Seized Opportunity and Chaotic Stab both operated.
Backstab DPS during and outside active disciplines was 120/110 for
Evasive, 116/126 for Defensive, 187/124 for Nimble and 170/121 for
Counterattack. Window time uses half-second samples and damage includes
secondary strikes at the same timestamp. Different survival and ability
availability prevent attributing the difference to a damage multiplier.
All four openers went 0/30 with Fortitude available. No basis for a
frontal damage fix.

## 5. Equivalent kits and the Shaman correction

All 16 shared plans use the same 20 items and five augments with five
qualifying points, Rogue third and 3,304 legal points. Compare within
this group. The [source list](entry-sources.csv) is supplemented by
Exalted Mrylokar's Bracer (404553, froglok chef in Sebilis) and Polished
Mrylokar's Boots (204556, undead jailer in Karnor's Castle). Both had
positive loot routes and version-zero spawns in the scratch data.
Checked held classes, race, slots, level, lore and sockets before export.
Monk purchases include both Way of Steel ranks and Rogue includes 287.

Melee priority crowded Turgur's Insects out of Monk/Shaman/Rogue.
The private controller now reserves a decision for an affordable pending
debuff ahead of melee specials while retaining healing priority and the
shared input interval. No extra action was granted. Counts are per 30
fights. Slow starts are attempts, not successful applications.

| First two classes | Rotation | Slow starts 800 / 1,200 | Kills 800 / 1,200 |
|---|---|---:|---:|
| Warrior/Cleric | Original | — | 0 / 0 |
| Monk/Cleric | Original | — | 0 / 0 |
| Warrior/Shaman | Original | 25 / 20 | 4 / 3 |
| Warrior/Shaman | Reserve with Malo | 27 / 21 | 3 / 1 |
| Warrior/Shaman | Reserve without Malo | 43 / 41 | 4 / 3 |
| Monk/Shaman | Original | 2 / 0 | 0 / 0 |
| Monk/Shaman | Reserve with Malo | 38 / 32 | 3 / 0 |
| Monk/Shaman | Reserve without Malo | 44 / 38 | 1 / 0 |

With Malo, Monk/Shaman won Druushk once and Hoshkar twice at 800 ms.
Its mean duration at 1,200 rose from 79 to 182 seconds. Warrior/Shaman
without Malo won Silverwing three times at both speeds and Druushk once
at 800. Preserve separate rotations for these comparisons. Expand seeds
and test a connected player before treating these small differences as
balance targets. Neither Xygoz nor Nexona fell in any of the 47 plans.

## Evidence and limits

See step-plans.csv for gear and rank/cost pairs, step-trials.csv for
individual results, step-summary.csv for aggregates and step-probe.patch
for the private probe changes against the previous harness and follow-up.
Run python -B docs/qa/kunark/check_step.py from the QA checkout.
All 120 full controls and 160 unaffected timing controls reproduced prior
fields. 58 checks passed across ten suites. Native binaries in run order
were 92d759976e3451bdcb501ebc1ef4d86355d5c822f213b0ff84c7507fc042cf91
and 4b5e0dee1ebf39f9ecd0dc9d84b36b77d9d924d9b04e1673c2e98cfbdd2b6262.
Raw evidence remains local. Removed fixtures, restored item data and
verified cache dd6bb8c77e0cee832f0084b0557a45f8df8b6f8f797a36ad46c124d98dedb738,
expansion 0 and both level caps 50. Both scratch containers stopped.
No boss, Classic, custom content, shared server, client or release changes.
No player-facing wiki impact or publication. No connected acceptance.
