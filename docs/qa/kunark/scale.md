# Pre-VP equipment scaling and combat trials

December 16, 2026. Isolated QA only. Keep both boss difficulty and
gameplay coefficients unchanged pending connected testing.

## Where the improvement came from

The upgraded items alone gave three wins. The very same loadouts with
the earned piece bonuses enabled gave 21. All 120 comparisons use the
same builds, purchased AA ranks, decision intervals, bosses and seeds.
The observed difference is a combined effect. This test cannot identify
the contribution of each damage, reuse or mana modifier independently.

| Gear variant | Qualifying pieces used | Wins / 120 | Mean fight seconds | Finishes below 200 mana |
|---|---:|---:|---:|---:|
| Normal | 0 | 0 | 196 | 83 |
| Only primary weapon upgraded | 0 | 0 | 196 | 84 |
| Only class helm and arms upgraded | 2 | 0 | 249 | 87 |
| Only necklace and belt upgraded | 2 | 0 | 261 | 78 |
| Four qualifying upgrades alone | 4 | 6 | 333 | 64 |
| Full kit with only arms reverted to Normal (helm) | 3 | 12 | 329 | 76 |
| Full kit, piece count suppressed (stats) | 0 | 3 | 252 | 99 |
| Full kit | 4 | 21 | 385 | 65 |

The four-piece row still uses a Normal weapon. The full row upgrades
nine slots. Mean time includes victories, deaths and timeouts. Full vs
stats changed Evasive reuse from 468 to 428 s. Monk raw DPS stayed
close (335 suppressed, 333 active), while low-mana endings dropped from
25 to eight and wins rose from three to 18. Rogue DPS rose from 108
to 234, Magician from 143 to 290 and Necromancer from 167 to 254.
Only Magician and Necromancer converted those gains into extra non-Monk
wins, two and one respectively, all on Silverwing.

All 240 full and Normal controls matched the prior scored fields
apart from run labels. Across 1,500 fights including controls and
diagnostic variants there were 66 wins, 1,433 deaths and one timeout.

| Dragon | Full kit / 20 | All variants / 250 |
|---|---:|---:|
| Silverwing | 8 | 26 |
| Phara Dar | 5 | 13 |
| Xygoz | 0 | 0 |
| Druushk | 3 | 6 |
| Nexona | 0 | 0 |
| Hoshkar | 5 | 21 |

## Rogue and caster decisions

The prior controller only loaded Fortitude with Warrior primary
disciplines. The new rescue option requires held Warrior plus a
Rogue primary discipline. It leaves both native timers and buff
exclusion intact. Compared Nimble and Counterattack at pull, at 55%
HP and at 55% with slower inputs. Fortitude started in 179/180 pulls.
No rejected requests. No kills. At 800 ms, immediate Counterattack
reached 289 DPS over 218 s on average. Delaying it reached 280 DPS
over 262 s. Evasive plus Fortitude delivered 234 DPS over 278 s.
Check effective damage during the active window against incoming melee
in connected play before raising sustained Rogue damage.

Mana-aware spacing sets the next nuke interval to 6.5 s below 75% mana
and 10 s below 55%. Other actions, including independent DoT retries,
still compete for inputs. Compare normal reserve, a fixed 800 or 1,800
mana reserve, and slower normal-reserve inputs. At 800 ms Magician
won at most one per 30 vs two at baseline. Necromancer won none vs one
at baseline. The slower Necromancer variant won once. Holding 1,800
extended mean Necromancer time from 392 to 447 s but timed out on
Phara Dar. Keep the ordinary rotation. Reserve and nuke spacing
also affect the opportunities for healing, pets and debuffs.

## Xygoz and Nexona

The pressure option moves the Fortitude trigger from below 40% to below
65% while silenced and Remedy from below 35% to below 48% during acid.
Native eligibility and other recovery rules still apply. The spell
ledger often reports unknown spell 65535 for healing. Remedy starts
and observed mana charges are separate measures of activity. Neither
is an attributed effective healing total.

- Players ended 18/20 baseline Xygoz pulls silenced. Estimated silence
  occupied 195.6 of the final 200 combined seconds. Melee accounted
  for 87,240 of 90,303 positive HP loss in those windows. There was
  one active heal interruption in 110 starts. Fortitude started only
  twice in both arms. Mean time went from 85 to 89 s. Earlier triggering
  alone did not solve the overlap with the active defensive discipline.
- Nexona acid remained active at all 20 endings. The last ten seconds
  per fight contained 117,808 melee and 26,049 acid HP loss. Earlier
  Remedy increased starts from 92 to 205 and mana charges from 83 to
  193. Mean time dropped from 305 to 278 s. Both policies ended below
  200 mana 12 times. Do not adopt the earlier trigger.

These windows sum positive incoming ledger losses and estimate silence
from sampled state. They cannot establish individual causes of death.
Next compare delaying Evasive until after the first silence with
keeping the rescue available, and test intermediate accessory and
weapon grades at fixed piece count. Keep the existing progression
rewards until those comparisons and connected pulls are available.

## What earns the bonuses

The private [Kunark raid candidate](candidate.md) counts upgraded gear
from a list of 122 base IDs, up to five qualifying equipped pieces. All
77 reviewed class armor families are included. The stock HP and mana
adjustments in ladder.py do not automatically qualify an accessory.
Splendid Copper Stud and Earring of Essence are outside the combat list.
There is no full-set check. Polished, Exalted and Ascended each count
once. The gates still require the appropriate levels, personal and global
era, version and encounter.

The four qualifying items in the [pre-VP loadouts](entry.md) are the
Polished class helm, Exalted class vambraces, Polished Necklace of
Superiority and Polished Acid Etched Girdle. At four pieces the existing
code adds 20 mana per tick, trims 40 seconds off Evasive or Defensive
reuse before other adjustments and reduces eligible support mana cost
by 12%. Additional damage, pet and mana effects depend on held classes.
Monk bypasses the newer role bonuses and retains the earlier sustain
benefits. The QA suppression switch zeros the piece count after encounter
validation. It leaves equipment and effects that only check the encounter
intact. This switch is absent from gameplay source.

[Stock audit](scale-stock.csv) covers 134 families in the isolated
cache baseline, four tiers each. No adjacent tier reduced HP, mana,
AC, ATK, healing, spell damage, resists or base damage. Class, race,
slot, required level, delay and worn effect remained identical. Only
10913 and 11668 add focus 2341 above Normal. None of the compared
loadouts use those two pieces. Swapping the class helm for a crown
also changes the item's own stats and possibly focus. Do not attribute
the entire earlier crown result to a lost piece.

## Reproduction and limits

[Plans](scale-plans.csv), [trials](scale-trials.csv), [summary](scale-summary.csv)
and [test-only patch](scale-probe.patch). Run python -B docs/qa/kunark/check_scale.py.
Apply the private differences to the prior entry controller and a copy
of zone/client_mods.cpp only. The scale probe SHA256 is
2d34a143ac81e245652f7da76a9b0419cd76c9173d9f506f438c9f9779521010.
Use QA_NO_PIECES18=1 only on stats plans, unset elsewhere. Use the
entry preparation and the same gear and augments with the listed
grades. Only the combat probes use these options. The original item
rows and cache were restored and the workers stopped. LocalDev reported
expansion 0 and both caps 50. No gameplay release, client pairing,
reload or public wiki changes. Existing wiki drift remains for review.

Level 60 Warrior/Cleric with one of four third classes. Five seeds per
dragon per plan, 900 s limit, shared 800 ms input interval or 1,200 ms
on slow. Actual spend 3,304 on Rogue precision and 3,402 otherwise.
These are farmed pre-VP raid sets and independent scripted pulls.
The test does not cover adds, human movement, client reuse displays or
connected player acceptance. Counts across variants include repeated
controls. Do not interpret pooled wins as player success probabilities.
