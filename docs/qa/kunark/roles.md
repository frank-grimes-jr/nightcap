# Kunark class equipment and AA diagnostics

December 16, 2026. Private native QA. No shared gameplay or client release.
Use the [matched baseline](matched.md) and the same isolated ladder item
cache. Keep the Classic and custom definitions, NPCs and AA ranks unchanged.

## What the test controls

Each plan covers all six individual VP dragons, five paired seeds each,
level 60 and a 900-second limit. Actions share an 800 ms decision interval,
or 1,200 ms on slower and robe1200. No adds or human movement errors.
Gear changes use the same quality in each slot. Matching quality and source
era controls investment approximately. Actual drop rarity and competition
differ, particularly on the Normal raid chest and legs.

- Pool keeps the matched items. It replaces the previous candidate lists
  with a held-class native catalog for each trio. Merge prior priorities,
  filter charged, grant-only and glyph entries and order dependencies
  using [roles.py](roles.py). Every purchase still passes the native gate
  and consumes points. The catalog comes from the level-60 private zone.
  Purchases of active AAs do not mean the controller uses all their buttons.
- Gear keeps those purchases. Deepwater goes to Paladin, Jaundiced Bone
  to Shaman, Elder Spiritist to Druid, Wild Lord's to Beastlord and
  Mrylokar's to Rogue. The remaining Cleric trios use Donal's. Substitute
  head, chest, arms, hands and legs. Fester comes from Chardok for Rogue,
  Vile Long Sword of Krissuz from Charasis for others. Keep the shield
  and all sockets. Gear changes measure the bundle together.
- Window changes healing on Xygoz and Nexona only. Use the otherwise
  unused disease cure gem for Divine Light on eligible Clerics. Below
  70% HP and with at least 1,200 mana, use it if acid is present, HP is
  under 55% or the boss is casting spell 840. Remedy still has priority
  below 35%. Superior Healing remains available. The larger heal never
  replaces Paladin Greater Healing. [Controller patch](roles-probe.patch).
  Corrected the trial reader to count Divine Light mana and rejected casts.
  Earlier light-plan heal-cost subtotals omit that spell.
- Budget tests use this policy with 1,800 or 2,400 points. Reserve
  compares 1,800 mana kept back for healing, more selective pet care,
  Ice Strike for Shaman and a melee-first Rogue. Blade tries the Charasis
  Blood Point on four builds. Robe tests Ghostly Robes for Improved Damage
  IV while retaining Improved Healing IV on Cloak of Piety.
- Zero, three and five vary Master Wu against gear at rank six. Single
  keeps rank six and requests Flying Kick alone. Steel0/1/2 isolate Way
  of Steel against budget2400. Precision0/3/6 isolate Precise Strikes
  after Precision 3. These rank controls leave refunded points unspent.
  Early moves the relevant skill ranks forward at 1,800 points.
  Exclude 90 duplicate Rogue fights that could not vary Precise Strikes
  in the original purchase order. The corrected controls reserve points
  before the purchase pass.

[Plans](roles-plans.csv) include slot IDs, augments, rank IDs and actual
costs. [Trials](roles-trials.csv) separate actual outcomes, effects and
mana. [Summary](roles-summary.csv) pools time for DPS and reports the
mean and median fight lengths. [AA review](roles-aa.csv) counts newly
included purchases missing from prior candidates. Check all controls
with `python -B docs/qa/kunark/check_roles.py`.

## Findings

All nine builds spent 3,402 when allowed to draw from the held-class
catalog. Previously omitted candidates accounted for 42 to 204 purchased
ranks per build. The earlier spending plateau was a test input problem.
This does not establish that acquiring those points is easy or that
every legal allocation performs equally. No AA rank or expansion changes.

### Monk and Rogue

At 800 ms, Warrior/Cleric/Monk with all other AA purchases fixed:

| Ability | Rank | AA spent | DPS | Wins / 30 |
|---|---:|---:|---:|---:|
| Way of Steel | 0 | 2,384 | 106 | 0 |
| Way of Steel | 1 | 2,391 | 226 | 1 |
| Way of Steel | 2 | 2,400 | 319 | 11 |
| Technique of Master Wu | 0 | 3,390 | 191 | 0 |
| Technique of Master Wu | 3 | 3,396 | 262 | 8 |
| Technique of Master Wu | 5 | 3,400 | 317 | 16 |
| Technique of Master Wu | 6 | 3,402 | 321 | 18 |

Way of Steel ranks 12706 and 12707 cost seven and nine points.
The exported rank effects include effect 220 with values 100 and 200
for each of six skills. The server's special_attacks.cpp calls
MonkSpecialAttack for the first strike and Master Wu extras. Its extra
attack chance quarters with each success. Both effects apply repeatedly
as more skills become available. Master Wu was already rank six at
1,800 in the baseline. Restricting the maximum build to Flying Kick
alone cut DPS to 198 with no wins. The observed scale warrants review,
but does not establish a duplicate application bug.

Moving Way of Steel first at 1,800 changed the rest of the allocation,
raising WAR/CLR/MNK from 102 to 320 DPS and 0 to 14 wins. PAL/WAR/MNK
rose from 93 to 248 with no wins at that budget. Holding other purchases
fixed on Rogue, Precise Strikes 0/3/6 yielded 96/99/102 DPS and no wins.
The initial Rogue plan exhausted its budget before Precision. The revised
test deliberately buys its three prerequisite ranks first.

### Class gear and healing

At 3,402 AA the WAR/CLR/MNK matched kit won 2/30. With the class kit
it won 18/30 at 800 ms and the pressure policy also won 18/30.
The latter cleared Silverwing, Phara Dar and Hoshkar five times each,
Druushk three times, Xygoz and Nexona zero. Slower inputs yielded 4/30.
PAL/WAR/MNK won 3/30 on class gear. None of the seven other trios won.

Compared with Window at 800 ms, swapping to Ghostly Robes raised DPS
from 145 to 199 on Necromancer, 135 to 166 on Magician and 104 to 116
on Enchanter. All three lost average fight time. Blood Point raised
Shaman from 102 to 113 DPS and 533 to 619 seconds, Beastlord from 115
to 132 and 383 to 474 seconds, Druid from 120 to 132 and 262 to 300,
and Rogue from 93 to 100 and 240 to 289. These are whole-item effects.
Damage ledger skill IDs can include proc damage. Avoid adding the
skill and spell subtotals to compute overall DPS.

In 40 Warrior/Cleric trials per dragon and policy, Window increased
mean time on Xygoz from 114 to 123 seconds and Nexona from 222 to
285. Nexona finishes below 200 mana increased from 10 to 27. No kills
on either target. Keep the pressure policy experimental.

## Decision

Prioritize testing class-specific offensive bonuses and skill frequency
at the same acquisition cost as Way of Steel. Compare sustained damage
per successful action, pet survival and mana efficiency before changing
live coefficients. Keep 1,800 and 2,400 as benchmarks, without an AA
entry requirement. Reproduce the early Monk allocation, Rogue prerequisite
chain, robe focus and Blood Point in connected QA. Log six VP pulls with
movement and adds, especially the timing of Xygoz silence and Nexona acid.

The private worker ran 2,790 fights across 93 plans, with 2,700 scored.
Scratch definitions and cache were restored and both isolated containers
stopped. LocalDev ruleset 1 read back expansion 0 and both caps 50.
No player-facing change or public wiki publication. Earlier wiki drift
remains under review. No owner in-game acceptance or deployment implied.
