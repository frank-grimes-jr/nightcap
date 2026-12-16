# First Veeshan's Peak kills and defensive cooldowns

December 16, 2026. Isolated tests on the private [raid candidate](candidate.md)
with the [corrected controller](pressure.md). No change to boss difficulty,
global expansion state, stock or custom definitions, AA ranks or client.

## Test design

- 59 plans × six stock dragons × seeds 11–15. Each plan contains 30
  independent level-60 pulls with a 900 second limit, 800 ms shared
  decisions or 1,200 ms for slow. Count timeouts as unsuccessful.
  All use native reuse, mana, recovery, resist and NPC processing.
  These are scripted single opponents. Connected movement, adds, latency,
  client cooldown display and human acceptance remain open.
- Warrior/Cleric plus Monk, Rogue, Magician or Necromancer. Mixed builds
  replace Warrior with Monk, retain Cleric and use the shared-budget
  third-class rotation. Keep the Monk exclusion from the prior private
  candidate. No third-class bonus experiment in this run.
- [Plans](entry-plans.csv) include actual native rank IDs and costs, slots
  1–20 with socket contents, decision interval, reserve and discipline.
  Source names refer to roles.md or pressure.md. Use the same preparation
  as the source, with ordinary triage, no advance warning for instant
  breath, and no proactive pressure threshold. Bare removes Resist Magic
  and Resist Fire only. Auto reserve keeps 2,100 mana on Xygoz and Nexona
  and 1,200 elsewhere. Alternate spells follow config/kunark-classes.csv.
- [Gear sources](entry-sources.csv) use pre-VP loot links and recipes.
  Verify base IDs with the 200,000 grade offset removed, held class and
  race masks, required levels, slot and socket types and lore groups.
  Keep Normal Prismatic scales from recipes 96920–96922. Two White Dragon
  Scales and one Red Dragon Scales item are required. The two ring tests use
  an Enchanted Platinum Bar with Jacinth or Diamond. Upgraded variants
  require direct tier rolls or reforging. Normal still includes raid gear,
  including items from Trakanon, Venril Sathir, Gorenaire and Faydedar.
  This is a pre-VP farming target. No first-day or solo acquisition time
  assumed. No VP rewards, captured character gear or Ascended shortcuts.
- [Controller patch](entry-probe.patch) applies to rotation_c.cpp from
  the prior private study. Allow Stonestance or Voiddance on held Monk
  and Nimble or Counterattack on held Rogue. Validate class and native
  timer group before loading the corresponding eligible tome. Activate at
  55% HP. Only Warrior Evasive and Defensive plans also use Fortitude
  below 40%. Evasive, Defensive and the tested class alternatives share
  timer 1. Fortitude uses timer 2. Never grant Fortitude to a mixed build
  without Warrior. Record successful starts, failed requests and timers.
  The previous controller excluded these non-Warrior options.

## What a first kill looks like

Start with Silverwing after upgrading a pre-VP set. Warrior/Cleric/Monk
won all five Silverwing seeds at each tested AA budget at 800 ms.
At 1,200 ms the full build won four Silverwing pulls and none elsewhere.
At 800 ms the baseline Warrior/Cleric/Magician won two Silverwing pulls,
Necromancer one, and Rogue none. Avoid an AA minimum based on these data.

| Warrior/Cleric/Monk | Silverwing | Phara Dar | Xygoz | Druushk | Nexona | Hoshkar |
|---|---:|---:|---:|---:|---:|---:|
| Normal gear, 3,402 | 0 | 0 | 0 | 0 | 0 | 0 |
| Upgraded, 1,800 | 5 | 3 | 0 | 0 | 0 | 5 |
| Upgraded, 2,400 | 5 | 1 | 0 | 0 | 0 | 5 |
| Upgraded, 3,402 | 5 | 5 | 0 | 3 | 0 | 5 |
| Upgraded, 3,402, slower | 4 | 0 | 0 | 0 | 0 | 0 |

Each cell covers five seeds. All three budgets bought Way of Steel
12706 and 12707. The 1,800 plan prioritizes early purchases. A difference
of two wins in five is weak evidence for a budget effect. Across four
Warrior/Cleric trios at the same full allocations, all-Normal sets earned
0/120 versus 21/120 with the mixed Normal, Polished and Exalted sets.
This changes base stats, focus and equipped-piece bonuses together.

## Resistance tradeoffs

Compare Monk, Rogue and Magician as third class. Each column below
summarizes 15 trials per boss. Values are mean opening resist, full
resists / deliveries logged for the spell, and mean survival seconds.
Counts reflect repeated casts during fights of different lengths.
Both native breath spells have a -150 resist adjustment. Xygoz 840
checks magic and Nexona 838 checks fire. Neither dragon fell.

| Setup | Xygoz MR | 840 counts | Seconds | Nexona FR | 838 counts | Seconds |
|---|---:|---:|---:|---:|---:|---:|
| Without both buffs | 251 | 25 / 43 | 64 | 176 | 25 / 285 | 269 |
| Class helm and both buffs | 291 | 75 / 44 | 104 | 216 | 106 / 218 | 285 |
| Crown of King Tranix | 308 | 74 / 42 | 106 | 216 | 83 / 174 | 222 |
| Reet Froglok Crown | 281 | 55 / 33 | 77 | 243 | 111 / 152 | 228 |
| Platinum Jacinth ring | 304 | 94 / 42 | 122 | 216 | 101 / 219 | 282 |
| Platinum Diamond ring | 298 | 79 / 45 | 114 | 223 | 94 / 206 | 263 |

Use both buffs. Try Jacinth specifically on Xygoz in connected tests.
Both crowns remove an upgraded qualifying class piece. Evasive starts
with 428 s remaining in the baseline and 438 s in the crown runs.
Across the full six dragons each crown yielded 4/90 against 20/90
for the class helm. The Diamond ring did not solve acid pressure.

## Defense and mana

Mean fight duration includes wins and timeouts. Non-Warrior
Monk/Cleric/Magician improved from 131 s without disciplines to 191 s
with Stonestance and 231 s with Voiddance. Monk/Cleric/Rogue went from
165 to 200 and 223 s respectively. Neither trio won. Monk/Cleric/Necromancer
won 4/30 without a discipline, 3/30 with Stonestance and 1/30 with
Voiddance. No single cooldown policy improved every build.

Warrior/Cleric/Rogue averaged 197 s without disciplines, 278 with Evasive
and Fortitude, 283 with Defensive and Fortitude, 235 with Nimble alone
and 201 with Counterattack alone. Counterattack reached 283 raw DPS
versus 234 on Evasive, with zero wins for either. Test combining a
Rogue opener with the separate Warrior rescue timer before changing
coefficients. The class-only arms intentionally isolate a single skill.

Scars of Sigil yielded 29.46 recorded nuke damage per mana versus 27.29
for Shock of Steel. Deflux yielded 15.85 versus 16.30 for Touch of Night.
The latter is damage efficiency only and excludes healing value. Neither
alternative nuke earned a win. A 12 s minimum between accepted nukes
produced no kills. Reserving 3,000 mana increased Magician mean time
from 351 to 410 s and Necromancer from 392 to 577 s, but wins dropped
from two to one and one to zero respectively. Six Necromancer timeouts
on the reserve plan. Keep the baseline spells and situational reserve.

## Reproduction and boundaries

[Scored trials](entry-trials.csv) and [summary](entry-summary.csv).
Run python -B docs/qa/kunark/check_entry.py. 1,170 fights at 3,402
spent, 360 Rogue precision fights at 3,304 spent from a 3,402 budget,
120 each at 1,800 and 2,400. All 120 reference fights matched prior
shared fields except labels. Zero rejected discipline requests.
The 1,770 total includes 120 kills, 1,633 deaths and 17 timeouts.
Repeated controls and experimental policies make the pooled win rate
unsuitable for predicting a player's odds.

Native entry probe SHA256
492ca01489900681f73ae66a4c893e854e1e53389df8e93c00b199d3f7563f96.
Scratch fixtures removed, original rows and cache restored, raw results
verified and compressed and workers stopped. LocalDev expansion 0,
both caps 50. No shared release, reload, client pairing or player-facing
wiki change. Prior wiki source drift still requires separate review.
