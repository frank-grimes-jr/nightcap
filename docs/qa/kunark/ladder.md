# Kunark armor, resistances and sustained combat

December 15, 2026. Isolated progression candidate. The shared era remains
Classic. No changes to NPCs, drop rates, Classic gear, custom equipment,
client files, spell definitions, AA ranks or combat coefficients.

## Candidate

[ladder.py](ladder.py) reads the [reviewed snapshot](ladder-stock.csv).
The 77 class armor families from [progression](progression.csv) had
stock routes in Sebilis, Karnor's Castle, Charasis or Chardok. Four
additional accessories are Dragon Hero Bracer, Necklace of Superiority,
Earring of Essence and Splendid Copper Stud. See [source routes](obtainable-sources.csv).
These are 11 seven-piece sets. Other classes retain access through their
class combinations and usable accessories. Silk gear, quests, augments
and shared items outside this list have no edits.

- Normal and Polished close roughly half the HP and mana gap to the
  previous next tier, in steps of five. Healing, Spell Damage and ATK
  increase by five only where the next tier already awarded more.
  A stat can tie at adjacent tiers. No reductions, no raw attribute or AC rounding.
- Resist floors of 5/10/15/20 target specific weaknesses on each tier.
  Helm covers magic, arms fire, wrist poison, gloves disease and boots
  cold. Chest covers magic, fire and cold. Legs cover poison and disease.
  Each complete Normal set gains ten in each resistance. Jewelry targets
  pairs. Existing stronger values win. Normal Necklace already meets both
  floors, leaving 323 changes across 324 checked definitions.
- Seven Normal Deepwater pieces gain 145 HP, 110 mana, 35 healing,
  5 Spell Damage and 35 ATK in total. Donal's gains 115 HP, 125 mana,
  35 healing and 10 Spell Damage. These are item sums before caps.
  No extra focus, haste or stacking exceptions.

## How to reproduce and roll back

Use only a character-free private measurement copy with the prior
[gear and spell baseline](obtainable.md), including its Donal's correction.
Verify the isolated host independently and bind its name to
`@kunark_qa_host` on the same MariaDB connection as `ladder.sql()`.
Require the 323 matching rows and 323 changes on first application.
A repeat changes zero rows. A partial match is drift. Stop and compare
the full snapshot. Reverse with `ladder.sql(True)` and compare again.
Rebuild shared item memory and refresh zone processes on either change.
A future shared rollout needs its own reviewed migration. No client pairing.
No public wiki update for private QA.

## Measurement

- Level 60, six native individual VP dragons, five matched seeds per
  dragon, 50 ms clock and 900 second cutoff. The controller reserves
  a shared decision every 800 or 1,200 ms. Movement, silence, casting,
  stuns, mana, spell recovery, individual skill timers and the server's
  purchase checks still apply. Pets and autoattack run independently.
  No adds, player latency distribution, pathing pressure or manual execution.
- [Plans](ladder-plans.csv) link to [equipment and sockets](obtainable-plans.csv).
  Zero retains a captured item. Paladin/Warrior/Monk retains Palwar's
  owned gear and sockets around projected upgrades. The Warrior/Cleric
  comparisons use mixed stock farm gear, a Normal shield and chest,
  three Normal crafted scales and no borrowed type 22 sockets.
  The later weapon comparison moves only the Polished Charasis sword
  or Chardok dagger to Exalted. Rare Trakanon and Venril items still
  require raid farming. No VP rewards or guaranteed upgrade rolls.
- Each rank/cost pair records a native purchase. The pool is bounded by
  the previously reviewed class lists. The role order prioritizes durability,
  mitigation, healing and mana, then critical spells, class skills and melee.
  A first pass skipped dependencies. The corrected order recursively visits
  prerequisite ranks already in the candidate list. Server eligibility and
  cost are decisive. This is a tested priority order, not an exhaustive search.
- [Probe patch](ladder-probe.patch) extends the previous private preparation
  harness. It puts a resistance debuff in a free spell gem, with a 30 second
  retry after acceptance. The next6 changes reserve the first five seconds
  for opening actions and space Kick or Backstab requests by at least
  six seconds. Earlier high-priority special requests could consume the
  whole decision window. Only the steady runs use this last change.
- [Trials](ladder-trials.csv) and [scores](ladder-summary.csv) retain all
  controls. DPS measures damage credited before regeneration. Net DPS
  uses boss HP lost over elapsed time, counting a kill as zero remaining
  and sampling the final trace on losses. End mana below 200 is a warning,
  not proof of the cause of death. Run `python -B docs/qa/kunark/check_ladder.py`.

## What changed in combat

Use the prior / aa controls for the original versus combat-first
purchases, before / after for the item-only change, and ordered for
dependency-aware buys. Paloldfirst and palnewfirst isolate armor changes
at the same 3,276 AA. The best prefix on Paladin refers to the full
original purchase order. End and non-Paladin final plans are diagnostic
high-frequency requests. Use palfinal and the seven steady plans for
the combined comparison. Some identical controls intentionally repeat.

The matched first set improved from 8 to 15 wins in 30. The farm set
with all 3,402 points moved from 19 to 21 wins. The matching 3,276 AA
later set went from 22 to 20. Five seeds per boss give limited precision.
The increase helps earlier progression and gives no grounds for another
across-the-board boost.

- Malo raised Bane of Nife from 2.83 to 4.20 damage per mana and median
  survival from 363 to 550 seconds. Insidious Decay raised Plague from
  3.04 to 6.28, but median survival fell from 495 to 414 seconds.
  DoT efficiency counts the DoT cost alone. The scorecard separates
  debuff mana. Tashanian cut Discordant Mind's full-resist share from
  88/362 to 63/404. Malosini itself failed 44 times in 63 resolutions.
  These effects are spell-specific. No general penetration bonus.
- Cannibalize increased median Shaman survival from 527 to 591 seconds
  with similar total DPS. Winged Death raised Druid DPS from 70 to 83.
  The lower Necromancer reserve improved damage from 102 to 119 DPS
  but lost 32 seconds of median survival. The higher Rogue reserve
  raised median survival from 340 to 423 seconds at a cost of five DPS.
- Beastlord pet care raised pet DPS from 4.3 to 8.7 and combined DPS
  from 68 to 69. Magician pet care raised pet DPS from 13.9 to 19.5
  but reduced combined DPS from 92 to 87. Use owner health and mana
  to decide whether a pet heal is worthwhile.
- In the initial 1,200 ms high-frequency tests Shaman and Enchanter
  never delivered their resistance debuff. Reserving the opener and
  pacing melee restored 28 Malo and 29 Tashanian deliveries across
  30 trials per build. These are controller fixes only.

## Combined results

Wins out of five in each column, in the same order as the scorecard.

| Third class or trio | AA | ms | Silverwing | Phara Dar | Xygoz | Druushk | Nexona | Hoshkar | DPS | Net DPS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| PAL/WAR/MNK | 3402 | 800 | 5 | 5 | 0 | 5 | 1 | 5 | 557.3 | 473.3 |
| PAL/WAR/MNK | 3402 | 1200 | 5 | 5 | 0 | 3 | 0 | 5 | 425.7 | 340.2 |
| PAL/WAR/MNK | 1800 | 800 | 3 | 0 | 0 | 0 | 0 | 0 | 223.0 | 139.3 |
| PAL/WAR/MNK | 1800 | 1200 | 0 | 0 | 0 | 0 | 0 | 0 | 177.0 | 93.7 |
| Shaman | 1800 | 800 | 0 | 0 | 0 | 0 | 0 | 0 | 85.0 | 15.8 |
| Shaman | 1800 | 1200 | 0 | 0 | 0 | 0 | 0 | 0 | 80.5 | 12.4 |
| Enchanter | 1800 | 800 | 0 | 0 | 0 | 0 | 0 | 0 | 81.1 | 11.3 |
| Enchanter | 1800 | 1200 | 0 | 0 | 0 | 0 | 0 | 0 | 74.1 | 9.3 |
| Magician | 1800 | 800 | 0 | 0 | 0 | 0 | 0 | 0 | 110.1 | 30.1 |
| Magician | 1800 | 1200 | 0 | 0 | 0 | 0 | 0 | 0 | 103.5 | 25.4 |
| Necromancer | 1800 | 800 | 0 | 0 | 0 | 0 | 0 | 0 | 143.3 | 62.1 |
| Necromancer | 1800 | 1200 | 0 | 0 | 0 | 0 | 0 | 0 | 120.1 | 40.9 |
| Druid | 1800 | 800 | 0 | 0 | 0 | 0 | 0 | 0 | 102.6 | 22.5 |
| Druid | 1800 | 1200 | 0 | 0 | 0 | 0 | 0 | 0 | 97.5 | 21.8 |
| Rogue | 1800 | 800 | 0 | 0 | 0 | 0 | 0 | 0 | 88.9 | 12.8 |
| Rogue | 1800 | 1200 | 0 | 0 | 0 | 0 | 0 | 0 | 85.7 | 11.6 |
| Beastlord | 1800 | 800 | 0 | 0 | 0 | 0 | 0 | 0 | 86.0 | 12.9 |
| Beastlord | 1800 | 1200 | 0 | 0 | 0 | 0 | 0 | 0 | 82.3 | 13.8 |

## Readiness

The 118 plans produced 3,540 trials, including 480 combined trials and
60 additional lower-budget Paladin trials. The mixed farm build at
3,402 AA cleared 21/30 and 18/30, including no Xygoz wins and one Nexona
win across the two cadences. Its 1,800 AA counterpart cleared 3/30 and
0/30. None of the seven 1,800 AA Warrior/Cleric trios cleared a dragon
with the revised pacing. Their gear, sockets and AA differ from Palwar's.
Run matched gear and AA comparisons before attributing the difference
to a class. Measure damage lost to healing, control and regeneration
on Xygoz and Nexona. No boss difficulty adjustment recommended.

Native checks verified equipped IDs and sockets, actual AA costs, class
spell access and input spacing. Rehearsed a mismatched snapshot, missing
host guard, repeat and rollback. Restored the original scratch cache and
definitions. LocalDev ruleset 1 read back expansion 0 and both caps 50.
No shared gameplay release or connected player acceptance. Existing wiki
source drift remains under review.

For connected QA on an approved isolated realm, compare Normal and
Polished Deepwater and Donal's in Sebilis and Karnor's Castle, check
sockets after zoning, and verify the necklace retains its Normal saves.
Record purchase totals after relogging. Compare slow and spell delivery
with and without the matched debuffs, then log an ordinary pull on each
of the six dragons in Veeshan's Peak with adds and movement included.
