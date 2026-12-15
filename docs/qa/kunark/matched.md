# Matched Kunark combat trials

December 15, 2026. Isolated tests at level 60 using the [armor candidate](ladder.md).
No change to bosses, global era, spell data, AA ranks, Classic or custom content.
Private test changes only. No shared release, client changes or wiki publication.

## Comparisons

Each row of the [plan manifest](matched-plans.csv) records all 20 slots in
order, with plus signs for the socket contents. All nine trios use the same
IDs, including the Normal Prismatic scales of Healing, Magic and Dodging.
The common kit begins with the last Warrior/Cleric Shaman farm build.
Replace the Cleric-exclusive pieces with Warrior armor and choose a
piercer for every build so Rogue can use Backstab. No captured Palwar
augments, hero weapon, VP rewards or assumed complete Ascended sets.

| Stock base | Grade used | Source |
|---|---|---|
| Cobalt Helm | Polished | Sebilis, froglok reet knight |
| Cobalt Vambraces | Exalted | Sebilis, froglok zol knight |
| Cobalt Gauntlets | Normal | Karnor's Castle, drolvarg captain |
| Cobalt Breastplate | Normal | Sebilis, Trakanon |
| Cobalt Greaves | Normal | Karnor's Castle, Venril Sathir |
| Intricate Silver Rapier | Exalted | Chardok, Loremaster Piza'tak |

The [remaining sources](obtainable-sources.csv) include rare Classic and Kunark
raid drops. This is a farming target, not a fresh 60 or a promise of acquisition
time. The common plate set loses healing compared with Donal's. It controls
for gear and cannot establish each trio's best possible kit. The PAL/WAR/MNK
projection retains its prior race, creation and class order. The other eight
are Warrior/Cleric with the named third class, including a new Monk control.
Differences between the two Monk builds cannot be assigned to one variable.

- No suffix means the original legal priority order with 1,200, 1,800 or
  2,400 points. The Monk control draws candidates from the prior Monk and
  Cleric lists. Native eligibility, prerequisites, costs and rank checks
  still apply. Rank/cost pairs report actual successful purchases.
- Buff upgrades Symbol of Naltron to Symbol of Marzin and adds eligible
  class preparation. Examples include Celerity and Regrowth, Swift Like
  the Wind and Clarity II, and the Necromancer's Vampiric Embrace and
  Servant of Bones. See [matched.py](matched.py) for the exact lists.
  Compare with the same role, cadence and budget. Multiple effects can
  change together.
- Light compares Divine Light at 70% HP with Superior Healing at 65%.
  Remedy remains the emergency option. This tests the whole policy.
- Combat prioritizes defensive and sustain ranks, melee and casting
  passives, then other choices before utility. Compare combat18 with
  buff18 to isolate purchase order. Combat34 requests 3,402 and shows
  actual spend when the candidate list exhausts. No unrestricted ranks.
  Paladin keeps Greater Healing and the previous legal self-buffs.

## Reproduction and checks

Use the prior private ladder setup, [probe adjustment](matched-probe.patch),
[trial rows](matched-trials.csv) and [summary](matched-summary.csv).
The earlier probe only recognized four exceptional pet summons in
preparation. It rejected Servant of Bones even though spell 1622 is an
allowed level 56 Necromancer drop, scroll 19305. The corrected probe
permits that summon after native class and beneficial checks. Supply
bone chips 13073, require the native class pet and send the attack command.
No spawned substitute. Exclude the six rejected setup attempts and eight
single-pull smoke checks. The replacement plans cover every seed and boss.

Each plan uses seeds 11–15 on all six individual native dragons with a
900-second limit. Movement and casting block decisions. Defensive,
healing, special and AA actions share an 800 or 1,200 ms decision cadence.
Kick and Backstab wait five seconds at the pull and at least six seconds
between requests. Monk skills use their individual timers and the shared
decision cadence. Autoattack and pets run independently. These are paced
simulations without adds or human movement errors. Time percentages are
fractions of trace samples. Net DPS counts boss health actually removed
using the last trace or zero remaining on death. Gross DPS includes damage
the boss recovers. End mana under 200 is a warning rather than proof of
death by exhaustion. Run `python -B docs/qa/kunark/check_matched.py`.

## Results

Each cell gives gross DPS and mean seconds fought, pooled over 60 fights (both cadences). Survival time includes kills and 900-second timeouts. Compare like-for-like columns. The last column shows actual purchases against the 3,402 allowance.

| Third class or trio | Base 1,800 | Buff 1,800 | Combat 1,800 | Buff 2,400 | Light 2,400 | Combat 3,402 | Spent |
|---|---:|---:|---:|---:|---:|---:|---:|
| PAL/WAR/MNK | 119.6 / 67 | n/a | 97.5 / 72 | n/a | n/a | 297.6 / 150 | 3402 |
| Monk | 154.2 / 303 | 153.6 / 316 | 205.4 / 303 | 266.5 / 301 | 319.8 / 263 | 331.3 / 316 | 3054 |
| Shaman | 76.9 / 324 | 93.3 / 338 | 104.9 / 314 | 102.5 / 348 | 102.4 / 349 | 102.5 / 348 | 2478 |
| Necromancer | 119.7 / 195 | 127.0 / 211 | 131.7 / 222 | 143.9 / 205 | 139.5 / 217 | 143.9 / 205 | 2478 |
| Beastlord | 84.5 / 252 | 96.7 / 251 | 106.5 / 276 | 102.5 / 273 | 106.9 / 246 | 102.5 / 273 | 2483 |
| Magician | 91.5 / 175 | 106.3 / 197 | 114.1 / 190 | 114.5 / 199 | 119.8 / 203 | 114.5 / 199 | 2478 |
| Druid | 89.4 / 185 | 104.9 / 170 | 111.4 / 172 | 110.9 / 174 | 112.9 / 183 | 110.9 / 174 | 2478 |
| Enchanter | 76.3 / 232 | 99.3 / 224 | 106.4 / 221 | 108.5 / 229 | 114.2 / 228 | 108.5 / 229 | 2478 |
| Rogue | 83.9 / 219 | 83.9 / 225 | 84.6 / 226 | 87.6 / 221 | 88.3 / 232 | 87.5 / 217 | 2603 |

## Interpretation

Only the Warrior/Cleric/Monk control won in the 4,140 scored trials.
At 3,054 spent and 800 ms, Silverwing went down twice in five pulls,
Druushk once and Hoshkar three times. No victories at 1,200 ms. No
trio beat Xygoz, Nexona or Phara Dar. The three original budget steps
produced no wins. Beastlord spent 2,399 of 2,400. The 3,402 allowance
is a sensitivity check, not an entry requirement.

Across 270 baseline pulls per boss, Xygoz silenced players in 11,271 of
30,275 samples. Of 8,791 samples below 35% HP, 4,826 were silenced.
Nexona's fire-resisted Stream of Acid was active in 48,796 of 51,243
samples and cost 2,773,899 of 10,503,151 incoming HP. Acid is not the
disease counter spell. No change to either dragon's resistance checks.
Across the eight Warrior/Cleric combinations, Light extended mean
survival from 84 to 106 seconds on Xygoz and from 107 to 174 on Nexona.
But 48/80 Nexona trials ended below 200 mana versus 9/80 with Superior
Healing. Test switching to Divine Light for pressure windows only.

Prioritize the revised 1,800 combat order on Shaman, Beastlord, Magician,
Druid and Enchanter. Retain Palwar's original order at this budget.
The seven non-Monk comparisons still only spent 2,478 to 2,603 at the
highest allowance. Test 1,800 as a preparation checkpoint and 2,400
as a first-attempt benchmark only. Do not set an AA gate from this run.
At 800 ms, 282 of the winning Monk plan's 387 DPS came from Monk skills.
Inspect skill scaling and compare class-appropriate equipment at matched
acquisition cost next. The prior Palwar farm projection won 21/30 at
800 ms with its owned gear and sockets. Changing that equipment and the
purchase plan together does not isolate the contribution of either one.

Restored all scratch definitions and the original cache. LocalDev ruleset
1 read back expansion 0 and both caps 50. Existing wiki drift remains
under review. For separate connected QA in an approved isolated realm,
verify all five sockets after zoning, summon Servant of Bones with bone
chips, then record Xygoz silence gaps and Nexona acid ticks against heal
starts, mana and HP. Repeat the six pulls with movement and adds before
drawing a release conclusion.
