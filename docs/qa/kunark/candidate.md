# Kunark raid scaling with Monk as the control

December 16, 2026. Private candidate only. Hold for further testing.

## Results

Paired against [the prior class equipment audit](roles.md) at 57a73683b.
The same 58 plans went from 68 wins, 1,648 deaths and 24 timeouts to
102 wins, 1,588 deaths and 50 timeouts. All 330 fights with a held Monk
matched every previous scored field except the run label. All 34 extra
wins came from Silverwing. The other 1,410 fights include variants of
the same seven Warrior/Cleric trios, so pooled rates are diagnostic only.

| Dragon | Previous wins / 290 | Candidate wins / 290 | Non-Monk mean seconds before / after | Non-Monk finishes below 200 mana before / after |
|---|---:|---:|---:|---:|
| Silverwing | 24 | 58 | 424 / 503 | 189 / 147 |
| Phara Dar | 16 | 16 | 443 / 546 | 194 / 178 |
| Xygoz | 0 | 0 | 99 / 104 | 0 / 0 |
| Druushk | 6 | 6 | 385 / 446 | 188 / 164 |
| Nexona | 0 | 0 | 255 / 297 | 136 / 91 |
| Hoshkar | 22 | 22 | 461 / 552 | 197 / 171 |

The last two columns cover 235 fights per dragon. Each example below
uses 3,402 spent AA and 800 ms shared decisions, with a separate Rogue
prerequisite test at 3,304. Net DPS is total boss HP lost per elapsed
second, including regeneration. Each row covers 30 fights.

| Third class and plan | Previous net DPS | Candidate net DPS | Candidate wins |
|---|---:|---:|---:|
| Monk window | 247.50 | 247.50 | 18 |
| Beastlord blade | 49.45 | 164.86 | 5 |
| Shaman blade | 34.31 | 121.57 | 5 |
| Magician robe | 83.20 | 217.47 | 2 |
| Necromancer robe | 114.96 | 166.53 | 0 |
| Druid blade | 48.45 | 125.55 | 0 |
| Enchanter robe | 35.55 | 113.92 | 0 |
| Rogue blade | 21.40 | 103.09 | 0 |
| Rogue precision6 | 23.90 | 110.29 | 0 |

- Across all variants Shaman earned 17, Beastlord 14 and Magician 3 wins.
  At 1,200 ms Monk fell to 4 wins, Shaman had 4, Beastlord 3 and
  Magician robe 0. Timing still matters.
- Rogue precision6 backstab ledger DPS rose from 27.5 to 72.8. Check
  successful frontal attacks and skill opportunities before adding damage.
  Skill and spell ledger categories can overlap.
- Magician robe pet uptime rose from 75% to 84% and pet DPS from 28 to 72.
  Beastlord blade went from 63% to 69% and 12 to 35 DPS. Shaman blade
  pet uptime reached only 31%. Uptime is summed pet seconds / fight seconds.
- Non-Monk low-mana finishes fell from 904 to 751. Xygoz killed quickly
  with mana remaining. Inspect silence and interrupted heals first.
  On Nexona isolate acid exposure and emergency heal timing. Combined
  trials cannot attribute the entire mana improvement to cheaper heals.
  Compare individual bonuses separately before further increases.

## Implementation

[Role formulas](../../../server-mods/code/common/kunark_roles.h) use the
existing KunarkSustain encounter and equipment gates in client_mods.cpp.
Require server and personal Kunark, levels 51–60, approved stock raid
combat and upgraded reviewed equipment. Count up to five pieces. Any
held Monk keeps the original curve. This deliberately excludes mixed
Monk/caster and Monk/pet builds from all new bonuses. Check that tradeoff
with mixed builds before promotion. No changes to NPCs, loot, AA ranks,
Classic or custom definitions, era settings or clients.

- attack.cpp adds 20 per piece on eligible melee hits, 25 with Beastlord,
  50 on kick/bash/frenzy or 150 on backstab. The addition cannot exceed
  twice the incoming hit value. Exclude archery and throwing. Reviewed
  summons gain 20 per piece per hit and take 8% less damage per piece
  from the qualifying opponent.
- effects.cpp adds 15% per piece to reviewed direct damage (cap 300
  per piece) and 10% per periodic tick (cap 60 per piece). Apply after
  existing bonuses. Exclude taps 1613 and 1618 from the new direct list.
- spells.cpp discounts remaining eligible offensive gem costs by 3% per
  piece. Under 70% HP, self casts of 9, 15 and 1518 save 4% per piece,
  1519 saves 6%. No change to heal amounts or focus item definitions.

## Verification and release boundary

Use [plans](roles-plans.csv) by plan name, [trials](candidate-trials.csv)
and [summary](candidate-summary.csv). Repeat the roles.md native procedure
with the same private ladder cache and controller. Five paired seeds
11–15 per dragon, 900 s limit, level 60, matching class kits, augments
and native rank purchases. Include 1,800 and 2,400 budgets and early AA
variants. Verified accepted rank IDs and costs against the prior manifest,
slot and socket identity, preparation and action gaps. No unrestricted
purchases. These are single pulls with simulated timing. Human movement,
adds, latency and connected acceptance remain open.

Run python -B docs/qa/kunark/check_candidate.py and compile
docs/qa/kunark/kunark_roles_test.cpp with C++17 and -Iserver-mods/code/common.
Separate private instrumented probe SHA256
6b7b0395adb1d98c5647715683df79ffa89b38d4a63b7a1babf4c1f6a500393d.
Uninstrumented zone linked as
77660186ae9cdc4e299feee752ae63cd1890e76ea6a4d1ca658abf9679e005a2.
Scratch fixtures removed and item rows and original cache restored.
LocalDev ruleset 1 remained at expansion 0 and both caps 50.

Any future release requires a zone rebuild and restart. No client pairing
or data migration. Before promotion test the six named VP dragons on an
isolated realm, compare zero and five pieces, repeat with Monk held, check
pet damage and self-heal mana above and below 70%, and confirm no bonus on
ordinary or custom targets. No shared deployment or player-facing wiki
change. Existing wiki source drift still needs separate review. Document
the gear and multiclass restrictions if this candidate ships.
