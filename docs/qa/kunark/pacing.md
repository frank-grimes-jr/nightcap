# Kunark encounter pacing · December 14, 2026

Private QA only, after [earned rewards](earned.md). Shared LocalDev and production
still read expansion 0 and caps 50. There is no public wiki or client release
impact. Keep public Kunark disabled. Older encounter and drop reports are baselines.

## Gameplay

- The original Peak uses five living guardians for the inner seal on doors 56
  and 57. All five must be down together. The check is zone-wide and repeats
  on each click. Skyfire is still keyless and the level 55 and personal gates
  remain. The script consumes both outcomes. Native distance handling stops
  an out-of-range packet falling through to ordinary door handling.
- [Timers](timers.csv) are in seconds. Six hours for Gorenaire, Talendor,
  Severilous, Faydedar, Venril and Trakanon. Three for Drusella, one for the
  Droga angry goblin, twelve for the six original Peak dragons and two for
  89 regular Peak enemies. Keep proportional variance. Chardok royalty retain
  two hours. The three elven dancers and inactive Peak spawns are unchanged.
- [Echo entries](echoes.csv) have zero weight until deliberately restored.
  This defers two Cipher actors across 51 possible slots. Keep the NPCs,
  recipes, other inhabitants, gear and all 7,018 eligible spawn points.
- For public version zero in Kunark and later, kunark_single_roll.h matches
  exact zone, NPC, table and pool IDs. Nine chest trophies get one 20% roll
  each on their respective bosses. Sixteen dedicated guaranteed quest pools
  produce one item apiece, including Trakanon's Tooth and the Head of Skargus.
  Standard equipment retains four rolls and the existing tier odds.
  Saved loot is not rerolled. Crescent wraps remain 2% per roll or 7.76% for
  at least one. No expansion, ability, HP, damage or global loot rule edits.

## Spell and ability review

Checked 16 raid NPCs, 76 level-eligible spell assignments including parent lists,
innate procs and numeric special abilities. Nine spells overlap holds on the
player catalog for levels 51–60. The NPC entries have both expansion bounds -1
and no content flags. These are inherited from shared lists 1–3. No contradictory
NPC restriction was found. Retain them pending observed behavior.

| NPC | Player-held overlaps |
|---|---|
| Gorenaire | Judgment, Ethereal Light, Aegolism, Blessed Armor of the Risen, Yaulp V |
| Queen Velazul | Ice Spear of Solist, Garrison's Superior Sundering |
| Drusella Sathir | Conglaciation of Bone, Torbas' Venom Blast |

Venril retains Deadly Lifetap despite no ordinary list casts. All six original
dragons retain summon, flurry and quadruple attack. Phara Dar retains slow
immunity. The revamped Protector waves belong to inactive ID 108048. Keep
those scripts separate. The list review does not measure actual casts or DPS.

## Operational evidence and recovery

Before any repeat installation independently identify the internal QA hostname,
verify synthetic accounts, no sessions and prior earned state. Stop the private
supervisor, snapshot affected rows and both files. Run pacing.py output with
@kunark_qa_host set in the same MariaDB session. Pair zone/client_packet.cpp,
zone/loot.cpp and common/kunark_single_roll.h in the existing QA build with
quests/veeshan/player.pl. Restart through the private supervisor. No ruleset,
world or client changes. The transaction rejects pending affected respawns
or conflicting saved actors. Only matching non-corpse public state is retimed.

Installed zone SHA256 cab3b467708a003a173c944673107b7e9aab5ae5aa46f12aa28fe379f3da2627.
Immediate rollback uses pacing.py --undo and /tmp/pre-pacing/zone and player.pl
in nc-krealm-game after checking drift. Preserve later character state, timers,
loot and corpses. The rollback was rehearsed inside a rolled-back transaction.
The previous zone hash was a528aadd053a15cad6529ff9532f5ad7f41316dd5ae2265cae1f88e600d8255d.

Evidence under artifacts/realm/pacing/current includes Kunark-encounters.html,
Raid-spells.csv and simulation.log. Run python docs/qa/kunark/check_pacing.py
artifacts/realm/encounters artifacts/realm/pacing/current. The 103 timers, 95
saved timer pairs, 44 Echo weights, unchanged boss data and modeled direct
drops passed. The triggered Skargus pool 22260 was checked separately.
Compiled tools/tests/fixtures/kunark_single_roll.cpp against the native tree.
Ran tools/tests/kunark_peak_seal.t against the installed script (121 assertions),
32 Skyfire checks, 90 earned Perl checks and the two Rile Lua paths. Six
50,000-kill simulations checked the model. Non-GM Virella entered the saved
Peak and camped. Connected fights, door passage and loot pickup are pending.

## Manual acceptance on the private realm

1. Enter from Skyfire without a key. Test both doors with any guardian up,
   then after Silverwing, Xygoz, Druushk, Nexona and Hoshkar are down. Both
   doors should open. Check again after a guardian respawns.
2. Check the Sebilis and Chardok locations for replacement inhabitants. Hand
   report 6474 to the Droga angry goblin. Verify Skargus gives one head and
   the goblin returns near one hour. His ten-minute fight timer stays.
3. Check fresh Trakanon and Peak corpses for one tooth on Trakanon, at most
   one respective trophy and normal equipment rolls. Check Gorenaire healing,
   Queen nukes and Drusella sustain when combat testing resumes.
