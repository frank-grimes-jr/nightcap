# Veeshan’s Peak combat trials · December 14, 2026

Private QA only. [All plans by dragon](raid-results.csv) use three seeds each.
Wins below are out of three attempts per column, using the new zone and a
15-minute limit. A timeout counts as neither a kill nor a death.

| Dragon | No discipline | Defensive | Evasive | Mend without discipline |
|---|---:|---:|---:|---:|
| Silverwing | 3 | 3 | 3 | 3 |
| Druushk | 3 | 2 | 2 | 1 |
| Xygoz | 0 | 0 | 1 | 1 |
| Phara Dar | 0 | 0 | 0 | 1 |
| Nexona | 0 | 0 | 0 | 0 |
| Hoshkar | 0 | 0 | 0 | 0 |

Nexona killed all 12, ten with under 167 mana. Hoshkar had 12 timeouts,
with median remaining health of 41.7–52.7% across plans. Try conserving mana
and testing emergency cast eligibility on Nexona. On Hoshkar measure sustained
damage after resists and regeneration. Replicate the isolated Phara Dar and
Xygoz wins with more seeds before treating them as reliable.

## Changes and measurements

The zone uses KunarkSustain::Encounter in client_mods.cpp. Require global and
personal era 1, level 51–60, version zero and current hate from a listed raid
NPC in its own zone. Opponent checks require the specific NPC. The three new
rules work independently of the prior five-piece sustain bonus.

- attack.cpp offsets Defensive’s melee modifier by 30 points and multiplies
  positive Evasive accuracy by 1.22. Archery and throwing are excluded.
  Across 2,498.3 matched seconds per plan, ordinary physical DPS without a
  discipline was 274.38 on both builds. Defensive rose from 157.68 to 228.86
  and Evasive from 192.12 to 244.85. Measured losses of 16.6% and 10.8% are
  slightly smaller than the approximate 20% and 15% targets. These are the
  original AA controls, paired by seed and dragon from 0.5s through the
  shortest run or 150s. Active buffs checked throughout.
- spells.cpp discounts default-cost gem Remedy on self below 35% HP at request.
  Base mana goes from 167 to 134 before focus. The most common net debit at
  cast completion was 147 before and 118 after. Tick overlap affects samples.
  The test driver still requires 167 to attempt it. No healing amount changes.
- attack.cpp and spell_effects.cpp limit ordinary stun saves to 85% including
  sequential melee rolls. Explicit immunities remain. At 105 raw AA resistance
  the paired runs went from zero stunned half-second samples to 172 for Monk
  and 136 for Wizard. These count time stunned, not independent stun attempts.

## Trial design

Native single-NPC AI, simulated time and transport, trained skills, level 60,
Ascended Peak loadout with Prismatic augments, 200 legal AA spent per run.
Three seeds per dragon. Baseline and candidate use byte-identical inputs.
The ten-minute results cover 180 fights each. Only Silverwing fell within ten
minutes. The Warrior/Cleric/Monk Evasive emergency plan went from 18 timeouts
to three wins and 15 timeouts without deaths. Warrior/Cleric/Wizard died in
all 54 candidate attempts. Median dragon HP remaining for its fast plan
improved from 41% to 35%. The extra 72 runs extend three Monk plans and add
Mend below 75%. Matching earlier trace prefixes are checked. Longer repeats
are not independent samples.

- Monk plain, def and evade use Superior Healing below 55% with no stun AAs.
  Fast reallocates 12 points to Stalwart Endurance III (75) and prioritizes
  Remedy below 35%. Protect and dodge add Defensive and Evasive respectively.
  Cap uses 21 reallocated points including Steadfast Will II (105) without a
  discipline. Mend uses fast plus Mend.
- Wizard uses Evasive, Superior below 70%, Lure of Lightning and a 1,500 mana
  reserve for healing. Steady uses 75 without Remedy. Fast adds Remedy. Cap
  adds Steadfast Will II. Discipline plans can try Fortitude below 40% when
  free. No AA definitions changed.

## Evidence and recovery

Private zone SHA-256 165fefa4c0093118dab12e69c9b689562e31692885505ecd81d876bdc9dfd794.
Rebuild zone after sustain.md. No client, world, item or spell cache changes.
For rollback with QA empty, stop the private supervisor, restore its saved
/tmp/pre-raid-1214-zone (3c2ccd09408c) and relaunch per the private procedure.
Recheck the caches, encounter rows and Virella login. Never install a probe.

Local artifacts/realm/balance/raid contains raidlogs.tar.gz and long.tar.gz.
Extract together and run check_raid_trials.py there. The final Mend rerun
reused the idle fast character after the first synthetic ID failed validation.
Serialize those two plans if replaying. Earlier invalid setup attempts are
excluded. Policy fixture tools/tests/fixtures/kunark_sustain.cpp passed,
including 15,876 resist pairs. Prior combat and sustain checkers passed.
Classic gear and locked progression control traces matched. Private Virella
entered VP and camped. Both shared targets verified at expansion 0, level 50.
No boss, Classic, custom data or global unlock changes. Wiki impact is private
only. Existing refresh drift remains for review. No public release.

Owner QA remains open. On the isolated realm repeat all six pulls with a
credited character, confirm discipline uptime and mana use on both sides of
35%, check stuns with stacked AAs, and verify adds, movement and resets.
Repeat outside raid hate to confirm normal costs and modifiers.
