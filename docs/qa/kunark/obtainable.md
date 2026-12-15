# Obtainable gear, resistance and DoT trials · December 15, 2026

Private candidate on branch codex/kunark-realm-20261213. Keep the six
encounters and the global Classic lock unchanged. No new custom items,
class tuning, AA adjustments or server deployment. The [prior paced
series](paced.md) is a sensitivity study with substantially better gear.
Use this report for acquisition decisions.

## What could a player earn?

The Paladin/Warrior/Monk projection starts from the saved 20 slots,
one-handed Fiery Avenger, shield, socket contents and 3,402 purchased AA.
Each row has five attempts per original dragon, with 800 ms between
combat decisions. The upgrade rows below retain the owner's compatible
augments. They replace twelve gear slots including all seven Deepwater
pieces, Earring of Essence, Shawl of Protection, Dragon Hero Bracer,
Cloak of Piety and Shield of the Water Dragon. These are pre-VP raid
goals. Trakanon and Venril Sathir are upstream dependencies.

| Set, no preparation | Silverwing | Phara Dar | Xygoz | Druushk | Nexona | Hoshkar | Wins |
|---|---:|---:|---:|---:|---:|---:|---:|
| Captured | 3 | 4 | 0 | 3 | 0 | 5 | 15 |
| Normal replacements | 1 | 3 | 0 | 2 | 0 | 3 | 9 |
| Polished replacements | 5 | 5 | 0 | 4 | 0 | 5 | 19 |
| Four Exalted, eight Polished | 5 | 4 | 0 | 4 | 2 | 5 | 20 |
| Ten Exalted, two Polished | 5 | 5 | 0 | 5 | 0 | 5 | 20 |

At Normal quality the unrefitted control won zero. Refitting raised HP
from 6,183 to 7,548. Preserve sockets and compare the resulting stats
before replacing developed Classic equipment. Fully upgraded resistance
gear from the previous study remains a long-term target. At 291 MR
before buffs the last set still struggled with Xygoz. There is no proven
single resistance threshold.

[Sources](obtainable-sources.csv) contain a direct loot link per new stock
family. Chance columns are table inputs and spawn weights. They do not
account for selection limits, competing drops, scripts or respawn times.
The shawl's dracoliche entry is only 1.37%. Cloak of Piety and the
Deepwater chest have Trakanon entries at 7% and 6%. Normal copies alone
would require 3, 12 and 48 units for Polished, Exalted and Ascended via
the Reforging Box. The isolated Zone loot rules also provide 20%, 5%
and 7% direct tier rolls on eligible items in zone/loot.cpp. Neither an
upgraded item nor a specific clear time is guaranteed. The Ascended
variants of normal scales are particularly expensive to craft.

[Plans](obtainable-plans.csv) list the 20 slot IDs in order. Zero means
an unchanged captured slot. The augments column uses slot and augment ID
or owned for a carried-over socket. The fit prefix retains existing
augments. For other trios fit transfers only the existing armor type 22
augments as a hypothetical shared progression comparison. Normal Prismatic
scales use the [Classic recipes](../../items/classic-prismatic/README.md).
Each consumes one scale and gem. No duplicate Ascended scales, VP
rewards or Fabled armor are required. Previously owned custom pieces
are retained only as inputs.

## Five resistances

[Coverage](obtainable-coverage.csv) groups equippable stock records by
earliest qualifying zone era, then quality. On Normal items the following
counts have at least one positive point. The same item can supply several
resistances.

| Source | Surveyed | Magic | Fire | Cold | Poison | Disease |
|---|---:|---:|---:|---:|---:|---:|
| Classic | 1,243 | 88 | 76 | 73 | 84 | 78 |
| Kunark before VP | 767 | 95 | 71 | 65 | 76 | 76 |

The survey filters positive spawn and loot links, version zero, expansion
bounds including Kunark, no required content flags, unconditional spawns,
level 60 or lower, a wearable slot and nonzero race/class masks. Scope is
selected outdoor, dungeon and raid zones. It omits VP, Fabled and Legendary
NPC pools, quest-only sources, generated loot and custom IDs. It does not
certify every drop or time to acquire. [Encounter spell lists](obtainable-encounters.csv)
show level-eligible detrimental direct entries for selected NPCs. Inherited
spells, scripts and melee procs are outside that table. Resist codes 1–5
are magic, fire, cold, poison and disease. Code 6 is a separate check.
Vox and Gorenaire use cold, Nagafen and Talendor use fire, Trakanon
uses poison. In VP, Nexona's Stream of Acid checks fire despite its name,
Hoshkar uses disease and Xygoz uses magic. No isolated cold or poison
breath is present on these six direct lists.

In matched Warrior/Cleric/Necromancer trials, Resist Magic moved MR
from 317 to 357. Xygoz's breath was fully resisted on 34 of 44 observed
checks without that buff and 146 of 149 with it. The corresponding
Resist Fire comparison on Nexona was 6/128 to 11/81. Resist Disease
on Hoshkar moved 6/132 to 30/125. These denominators are recorded full
resists plus deliveries, including partial deliveries. Time alive changes
exposure. The Cleric controls still had zero kills. The full set of buffs
does not replace offensive output or mana sustain.

## Periodic damage

The matched 200-AA Warrior/Cleric controls change the third class and its
spell selection. Damage per mana includes resisted applications. Full
damage is mean recorded damage in a completed debuff window. Completion
means the native duration reached zero or expired from its last tick.
Partial windows count toward fight totals. A request can fail before any
resist check. The server splits bonus DoT damage across duration. The
Kunark periodic allowlist in common/kunark_sustain.h is selective.

| Spell | Fully resisted | Applied | Completed | Mean full damage | Damage/mana |
|---|---:|---:|---:|---:|---:|
| Bane of Nife | 65 | 15 | 13 | 3,154 | 1.89 |
| Plague | 77 | 21 | 15 | 2,436 | 3.22 |
| Envenomed Bolt | 82 | 21 | 18 | 2,023 | 3.19 |
| Winged Death | 5 | 51 | 32 | 2,572 | 14.38 |
| Breath of Ro | 23 | 37 | 19 | 1,750 | 6.16 |
| Drifting Death | 5 | 50 | 31 | 1,854 | 9.38 |
| Splurt | 16 | 43 | 30 | 4,100 | 19.36 |
| Cessation of Cor | 98 | 28 | 24 | 2,529 | 4.91 |
| Pyrocruor | 4 | 70 | 65 | 2,287 | 10.34 |

Bane landed rarely, but 13 of 15 applications ran their full course.
Test matched poison/disease resistance debuffs before boosting damage.
Keep slow in the Shaman rotation. Dropping Bane and retaining slow
averaged 261 seconds versus 112 without either. Winged Death and Splurt
have a -100 resist adjustment. Compare [individual windows](obtainable-durations.csv)
with [fight outcomes](obtainable-trials.csv).

## Class comparisons

The Warrior/Cleric trios did not win a fight in the scored comparison
plans. Keep this as a readiness issue. The prior fully Ascended class
choices gave a misleading impression of first-clear access. Legal spend
and the common gear selection differ from the Paladin projection.
Veteran controls requested 3,402 and spent 2,478 to 2,603 from the
replayed rank lists. Those lists do not exhaust every class-specific
choice. These results cannot establish an inherent class limit.

- Rogue at 500 AA went from 75 to 91 DPS with frontal Backstab. The
  higher reserve increased mean survival from 140 to 173 seconds but
  reduced overall DPS to 85.
- At 200 AA Beastlord slow increased mean survival from 124 to 177
  seconds. Pet care raised pet DPS from seven to 13 with little change
  to combined DPS. Magician pet care raised combined DPS from 98 to 107.
- Druid increased from 72 to 99 DPS with Winged Death. Enchanter with
  Languid Pace averaged 155 seconds versus 123 using the baseline.
- At 1,800 points the mixed Shaman had nine timeouts and the veteran
  21. Other builds died before the 900-second limit even after investing
  heavily. Inspect class-specific AA allocation, weapon upgrades, critical
  focus access, heal timing and mana use before moving damage coefficients.

Plan suffixes first and farm use base items for the rare raid pieces and
a mix of earlier upgrades for common slots. Normal uses base items plus
the three crafted scales. Mixed uses four Ascended pieces, remaining
slots Polished or Exalted. Veteran changes the AA budget. The initial
200/500 point comparisons use the mixed gear without crafted scales.
Focus on paired differences within each family.

## Fixes and checks

- [Vambraces correction](vambraces.py) changes only itemtype 11 to 10
  on stock IDs 4566, 204566, 404566 and 604566. The only linked stock
  drop found was Sebilis. All four identify as Cleric arms with type 7
  and 22 slots and click 312. Native armor-only scale fitting rejected
  the miscellaneous type. The isolated rule for ordinary manual augment
  enforcement was false, so manual insertion may still work. Advanced
  loot refits and the strict fixture check item type directly.
  Forward, no-op repeat, rollback and mismatched input were exercised
  on a character-free measurement DB. Full-row comparison showed only
  itemtype changed. Rebuild the item cache and refresh zone processes
  together if later approved for deployment. No client change.
- The earlier Enchanter used held spell Dementia. Current tests use
  Discordant Mind or Anarchy. The widened database also let the Paladin
  prepare Resist Fire and Resist Cold. Resist Poison requires a later
  level. The [catalog gate](check_obtainable.py) rejects all three on
  that trio. Excluded 12 plans and their 360 fights from scoring.
  Paladin self-buffs are limited to eligible spells. The five-way buff
  test uses Cleric. See [spell routes](obtainable-spells.csv).
- [Probe changes](obtainable-harness.patch) apply to private copies of
  aware_c and ten_spells as eleven_c and eleven_spells, then eleven_c
  as prepare_c. Native logs separate complete resists from delivery,
  track duration transitions and capture pull resistances. A failed
  preparation attempt now waits at least 800 ms and the spell recovery
  time. A bounded retry cannot grant a spell or bypass native acceptance.
- [Scorecard](obtainable-summary.csv) uses seeds 11–15 per dragon, the
  50 ms native simulation clock, one decision every 800 ms, 1,200 ms
  sensitivity cases, and a 900 s timeout. Autoattack and pets run
  independently. The 4,770 scored fights cover 159 plans and 876 distinct purchased
  ranks. Each run checks native equipment and accepted AA costs.
  No adds or human movement. Connected QA remains open. No shared
  release, global unlock or public wiki change. Prior wiki drift remains
  under review. Run `python -B docs/qa/kunark/check_obtainable.py`.
