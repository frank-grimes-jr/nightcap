# Rounded gear: bounded native results

All 420 native cases completed: 120 pressure/healing, 50 melee and 40 full-AI
encounters in each arm. The exact same compiled diagnostics, case inputs, legal
AA purchases and five paired seeds were used before and after. The only changed
fixture data were the authorized stat vectors. `results.json` retains aggregate
outcomes and binary/cache/input hashes; raw evidence stays outside Git.
`cache-field-verification.json` independently checks all 2,952 typed stat values
for the 123 tested definitions in the exact rounded cache used by the tests.

## Healing and resources

All 120 pressure cases survived the three-minute duration in both arms. Every
sampled HP pool, mana pool, Heal Amount, Spell Damage and heal result stayed equal
or increased. Cast times stayed identical, including Greater Healing. These are
actual derived totals, so formulas can still produce numbers that are not multiples
of five even though the underlying positive item fields have been rounded.

| Cohort, AA-on | HP | Mana | Greater Healing sample | Light Healing sample |
|---|---:|---:|---:|---:|
| Pre-raid PAL/WAR | 2,884 → 2,917 | 1,671 → 1,752 | 588 → 588 | 133 → 133 |
| Raid PAL/WAR | 5,829 → 6,143 | 3,807 → 4,230 | 1,305 → 1,333 | 386 → 394 |
| Full healing augments | 7,179 → 8,019 | 5,756 → 6,810 | 2,718 → 2,879 | 877 → 930 |
| Observed worn definitions | 5,530 → 5,801 | 4,035 → 4,311 | 1,265 → 1,313 | 361 → 378 |

The full augment cohort gains approximately 11.7% HP and 18.3% mana. Rounding
many small heroic fields is a meaningful power increase, not purely cosmetic.
Heroic WIS growth can increase healing even when total Heal Amount is unchanged.

## Melee and full encounters

Five-seed median component DPS with the diagnostic's legal offensive AA purchases:

| Cohort | Actual AA spent | Total DPS before → after |
|---|---:|---:|
| Ordinary PAL/WAR | 39 | 8.91 → 8.91 |
| Raid PAL/WAR | 60 | 131.58 → 138.88 |
| Raid ROG/WAR, rear skill control | 126 | 262.22 → 276.43 |
| Raid WAR/MNK | 88 | 1,744.38 → 1,716.78 |
| Observed worn definitions, automatic attacks | 60 | 63.97 → 68.52 |

The Monk weapon-only component increased from 204.38 to 214.94 DPS while total
DPS fell about 1.6% across this small sample. Native avoidance/skill decisions
change subsequent RNG consumption. Preserve that result; paired seeds do not
promise identical event sequences or a monotonic result in every trial. No skill
or weapon coefficient changed.

Forty Nagafen full-AI trials per arm produced 13 → 16 victories, 12 → 5 deaths,
and 15 → 19 timeouts. Each build/heal combination has only five seeds. Requested
AA budget was 200; actual spent was 198 for PAL/WAR and WAR/PAL/MNK and 200 for
WAR/CLR/WIZ, with identical owned ranks in both arms.

- WAR/PAL/MNK won all ten trials in both arms, with median victory times around
  36–38 seconds before and 36 seconds after. Its existing dominance remains.
- WAR/CLR/WIZ with Superior Healing improved from three to five wins; Light
  Healing improved from zero to one win, with two deaths still present.
- Pre-boss PAL/WAR still had no wins; deaths fell from five to three across its
  two healing choices. Rounding does not establish solo parity or solve all
  encounter limitations.
- Observed worn-definition PAL/WAR with Light Healing improved from two deaths
  to zero, but all five rounded trials still timed out. With Greater Healing,
  both arms survived all five trials, while median remaining boss HP worsened
  from 7,412 to 9,236. That divergent combat outcome is retained, not suppressed.

These results support the authorized bounded rounding change without an observed
formula regression or loss of Greater Healing strength. They do not establish
universal balance, every-expansion safety or live player acceptance. The strongest
Monk build remains much faster than the two-class healing control, and the full
augment stat increase deserves explicit in-game checks. Do not claim class parity.

## In-game QA still required

Verify item links and equipped totals for stock, custom and augmented gear;
confirm training-slot items still grant no worn stats; compare Greater and Light
heals, cast times and mana on the same loadout. Check melee and sustained healing
in a normal Classic fight and a prepared raid encounter. Existing difficulty,
interruptions and resource decisions should remain visible. These scripted arenas
do not test a human player's movement, full raid rooms or instance attunement data.
