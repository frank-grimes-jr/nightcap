# Kunark combat windows and extended trials

Private native QA on December 16, 2026. Source 737c8d4a0, previous
[timing study](timing.md). No gameplay edits, shared service changes,
client pairing, promotion or connected player acceptance. Classic,
custom content and boss difficulty remain unchanged. No player-facing
wiki impact. Hold balance changes pending connected evidence.

## Four of five apparent timeouts became victories

Warrior/Cleric/Monk with 3,402 legal points and the previous upgraded
pre-VP loadout. Five seeds per cell. The 30-minute ceiling is diagnostic.
The normal ceiling remains 15 minutes.

| Dragon | 800 ms either ceiling | 1,200 ms at 15 min | 1,200 ms at 30 min |
|---|---:|---:|---:|
| Silverwing | 5 | 4 | 4 |
| Phara Dar | 5 | 0 | 1 |
| Xygoz | 0 | 0 | 0 |
| Druushk | 2 | 0 | 0 |
| Nexona | 0 | 0 | 0 |
| Hoshkar | 5 | 0 | 3 |
| Total / 30 | 17 | 4 | 8 |

All 55 fights that finished inside the original limit reproduced prior
fields. The five remaining fights matched the original boss HP and player
mana at 900 s. They were replayed from the pull. The extended sample
does not establish that every future timeout is sustainable.

| Dragon and seed | Boss HP at 900 s | Mana | Result | Seconds |
|---|---:|---:|---|---:|
| Phara Dar 11 | 39,197 | 160 | Kill | 1,147.10 |
| Hoshkar 11 | 27,548 | 689 | Death | 1,078.30 |
| Hoshkar 13 | 15,412 | 557 | Kill | 1,028.35 |
| Hoshkar 14 | 7,957 | 1,085 | Kill | 978.50 |
| Hoshkar 15 | 17,193 | 1,147 | Kill | 1,044.05 |

Restricting Monk to Flying Kick, Tiger Claw and Eagle Strike reduced
800 ms DPS from 337 to 309 and victories from 17 to 11. At 1,200 ms
DPS fell from 254 to 247 and wins stayed at four under the normal
limit. Retain the broader rotation. Use longer runs to resolve remaining
timeouts separately before treating them as losses.

## Matched class tools

Each foundation held Cleric and Rogue with identical 20 slots, five
augments and 2,687/2,687 legal points. No unspent points. The Monk kit
above is a separate benchmark. Same-priority inputs, 200 ms idle checks,
native timers, cast and recovery restrictions. Mean fight seconds below
cover all 30 trials per pace. All these shared-kit variants still lost.
These tests isolate tools and do not represent optimized class rankings.

| Variation | 800 ms | 1,200 ms |
|---|---:|---:|
| Paladin, Lay on Hands owned but idle | 92 | 78 |
| Paladin, request below 38% HP | 104 | 91 |
| Shadow Knight, original reserve | 97 | 78 |
| Shadow Knight, original nuke at 1,800 reserve | 72 | 82 |
| Shadow Knight, Drain Soul at 1,800 reserve | 84 | 80 |
| Bard, previous control | 71 | 73 |
| Bard, fixed Cantata gem | 69 | 75 |
| Ranger, previous control | 76 | 76 |
| Ranger, Thorncoat | 78 | 81 |

* Both Paladin plans purchased ranks 7850–7859 for zero additional
  points. The native AA path recorded 49 starts from 57 attempts with
  225,057 net immediate HP across attempts. The simulated timer resets
  between independent fights. A fresh activation on every live pull
  cannot be assumed.
* The old reserve of 3,500 exceeded the Shadow Knight's starting 3,405
  mana. No paid nukes occurred in 60 controls. Correcting that policy
  enabled 267 paid original nukes or 389 paid Drain Souls. At equal
  reserve Drain Soul raised DPS from 196 to 281 and 210 to 250 at the
  two speeds. It restored 294,406 of 866,561 requested HP (34%).
  Consider reserving casts until injured in connected testing. More
  frequent attacks alone did not establish a survival benefit.
* Cantata of Replenishment used a fixed gem, checked silence and recovery,
  and shared the input interval with Backstab. There were 90 accepted
  requests. Thorncoat was active at the pull. Neither delivered a clear
  path to a kill.

## Xygoz and Nexona

Use within-speed comparisons. Under the corrected idle schedule, waiting
for silence to clear (maximum 60 s) with the earlier 65% emergency
threshold changed mean Xygoz duration from 201 to 157 s at 800 ms and
90 to 103 s at 1,200 ms. This combined policy does not consistently
improve the Monk benchmark. All ten delayed fights reached Fortitude
expiration. Five were silenced at that sample. Four received no positive
healing event afterward. The next ten seconds, truncated by death,
contained 36,875 melee HP loss across those ten fights. Sampled buff
boundaries have about half-second resolution. Keep both openers available.

On Nexona the baseline acid exposure was about 98% at both speeds.
Raising the direct heal threshold from 65% to 80% during acid changed
mean seconds from 341 to 332 and 340 to 341. DPS dropped from 299 to
244 and 231 to 198. Only two observed transitions out of acid occurred
in the ten early-heal runs and none in the ten controls. The trace
offers too few gaps to establish a reliable between-acid recovery
rotation. Neither dragon fell. Preserve direct healing and the normal
threshold. Test connected silence, self-healing and actual hotbar cadence
before adjusting difficulty.

## Reproduction and limits

24 plans × six original dragons × seeds 11–15 = 720 native trials.
103 kills, 601 deaths and 16 timeouts include replays and alternative
strategies. Avoid pooled win-rate claims. Reuse the prior timing sources
and gear through windows-plans.csv control keys. The table records
native purchase order and costs. See windows-trials.csv, windows-summary.csv,
windows-probe.patch and check_windows.py. The probe patch applies to
private idle_c.cpp and read20.py. The new parser uses the immediate
before/after AA HP values because the healing ledger can omit spell IDs.
The old TAP9 logger only covered spell 1613. For 447 the parser requires
matching counts for every damage timestamp and sums the corresponding
heals. This attribution assumes no unrelated same-tick replacement.
Missing HP before the tap is unknown and marked -1.

The local round21 evidence includes the private runner, cases, flags,
parser, proof hashes and restore receipt. SHA-256 for the study probe
was 97c398c65c6f6ceaa22620796779446f7fa930e686b652ee7ef0a7e3e866adb2.
Untracked aa-parity, epics and kunark artifact directories were excluded.
The worker verified all 720 compressed traces against the original
hashes. Removed 24 fixtures and restored all three scratch item changes
and the original item cache. Both workers stopped. Local expansion 0,
level caps 50. No deployment.

Run python -B docs/qa/kunark/check_windows.py and the Kunark QA skill
audit, plan and verify commands with windows-plans.csv and windows-trials.csv.
Only extend800 and extend1200 opt into the longer bound. The normal
validator rejects those rows without an explicit opt-in. 86 checks and
eight standalone checks passed. Historical combined and raid_trials
exporters were not rerun.

Independent review checked the 720 unique keys and 180 matching control
rows against the previous study. The Paladin control deliberately gained
ten free ranks in both arms. The comparison holds spend fixed. Full
trace prefixes and independent re-extraction of archived events remain
unverified. The startup guard matched the cache hash recorded in
timing.md and the restore receipt records that same hash.
