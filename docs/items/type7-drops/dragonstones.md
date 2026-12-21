# Prismatic Dragonstones and raid trophy release

December 20, 2026. The gameplay revision is 0e71335c5. This release includes
75db1f262 for the 74-area Type 7 system and 48d30092b for trainable Type 22
trophies. [Type 7 guide](README.md) · [Item values](catalog.md) ·
[Trophy values](../raid-trophies/stats.md). Main 5b94f688a is live on OVH. Player acceptance remains open.

## How the roll works

The Peak gives a level 60 reward for difficult Kunark content without a
second general gem roll. In version zero of zone 108, eligible level 55+
kills of NPC types 108500–108513 and 108517 can replace a Deepfire Opal with
the same Dragonstone design. All 15 templates on the current roster are
level 60 or higher. Leave the underlying design weights and quality draw
alone. No effect on the existing 14 stock Peak drops, crafted scales, core
dragon tables, 20% independent chest trophy, or the bosses themselves.

| Kill | Deepfire Opal | Dragonstone | Neither of these |
|---|---:|---:|---:|
| Regular racnar, guardian wurm or lava drake | 1.5% | 0.5% | 98% |
| Ancient racnar or any of the six dragons | 4.5% | 1.5% | 94% |

A full clear of 88 ordinary spawns, one rare and six bosses would average
0.545 stones. The chance of at least one is 1 − 0.995^88 × 0.985^7, about
42.1%, assuming independent eligible kills. This is a roster estimate.
There is no guaranteed drop. Six bosses alone give about 8.7%.

The same 48/32/20 percent weights apply to accessory, armor and held
designs. The [catalog](catalog.md) lists each choice. Against the matching
Deepfire Opal at the same quality, a Dragonstone adds at most 10 to a pool
and at most 1 to AC, ATK or a resist. No added accuracy, heal amount, spell
damage, proc or heroic stat. The separate level 50 crafted scales have strong
combined pools and focuses. A stress calculation across 21 theoretical
sockets gives at most 145 extra HP or mana, 8 AC and 13 ATK at Ascended.
Each maximum can require different choices. The 160 raw heal or spell
damage ceiling from these 21 gems is unchanged. No cap or AA changes.

## Matched native study

The private round 23 simulator used a disposable copy of a stopped Kunark
fixture on an internal Docker network. Recorded initial class slots 2 and
7 for synthetic Warriors 956100 and 956105. Left the arm socket empty in
every case because this probe rejects the type 11 vambraces with 9603.
The live enforcement rules differ. This probe is not evidence of a live
socket rejection. Rebuilt the cloned item cache with the new loader after
60 baseline pulls. No active LocalDev or OVH player state was used.

Level 60 Warrior/Cleric/Monk, seven Ascended class pieces, 810 ranks costing
3,402 AA, same ordered purchases as monkfull in
[step-plans.csv](../../qa/kunark/step-plans.csv). Each row uses all six
dragons for seeds 11–15 at both minimum input gaps. No discipline started.
Time limit 1,800 seconds, maximum elapsed 834.6. The 300 scored fights
exclude a separate smoke run. Each results column counts NPC deaths in
30 attempts. One player died on the same tick as the boss.

| Helm Type 7 / chest Type 22 | HP | Mana | 800 ms | 1,200 ms |
|---|---:|---:|---:|---:|
| Healing 9607 / previous 963221 | 7,993 | 5,115 | 9 | 0 |
| Healing 9607 / new 963221 | 8,250 | 5,205 | 12 | 0 |
| Ascended Opal 786435 / new 963221 | 8,262 | 5,145 | 13 | 1 |
| Ascended Dragonstone 786443 / new 963221 | 8,273 | 5,145 | 13 | 2 |
| 786443 / Ascended 963317 | 8,550 | 5,235 | 13 (12 survived) | 1 |

The last three 800 ms rows had four Silverwing deaths, four Phara Dar
deaths and five Hoshkar deaths. No Xygoz, Druushk or Nexona deaths.
Silverwing seed 12 ended with both dead for the last row. The direct
Opal versus Dragonstone comparison changes only helm socket zero. The
only outcome change was Silverwing seed 11 at 1,200 ms. The 10 item HP
delta produced 11 character HP with this build. This small sample cannot
establish success rates for other classes or rotations. Current connected
play, AA permissions, caster, pet, leveling and sustained session effects
need separate validation. The combat engine was archived, not the new
production zone. The cache and test scripts were isolated. The original
fixture remained stopped. Retired the disposable database, volume, internal
network and probe. An independent reviewer verified the private archive,
ordered AA costs, input differences, stats and outcomes.

## Reproduction and release boundaries

- Run the generators and both MariaDB rehearsals from the paired runbooks.
  Both passed with the production-shaped schema in disposable MariaDB.
  The focused native tests cover 720,000 roll outcomes and check each tier.
  The integrated regression run had 51 passes and two opt-in database skips
  for Consume Item and AA payment. See [build and study hashes](study.json).
- Recheck expansion, version, level and flags. Test the compiled award hook
  and the generated catalog together. Pair zone, world and shared_memory,
  install both guarded migrations with the game stopped after verifying
  the backup. Verify 25 upgraded and 267 new definitions and all unaffected
  cache records. No client update. The existing Deepwater Pearl trophy
  963202 and miscellaneous item 33961 have the same name. Use IDs.
- Before reopening, a failure requires restoring the prior 25 definitions,
  removing only unclaimed new rows and restoring the prior image and cache.
  Once players can earn items, preserve every ID, embedded augment and XP
  record. Disable future awards with a forward correction if necessary.
- The earlier map tool and NPC Admin merges add offline tools only. The bag
  sorting merge records an existing deployment. No new player command,
  replacement client, hosted admin UI or NPC edit accompanies those merges.

## Exact player QA

1. In original Veeshan’s Peak log ordinary racnars, guardian wurms, lava
   drakes and the ancient racnar separately. Kill Silverwing, Phara Dar,
   Xygoz, Druushk, Nexona and Hoshkar. Keep zero drops in the sample. Check
   at most one general gem per eligible kill and no Dragonstone plus Opal.
   A trophy can coexist. Check comparable Sebilis kills give no Dragonstone.
2. Try a level 60 Bastion on a Type 7 helm, Shelter on jewelry and Precision
   on a compatible held item. Compare the matching Opal and a crafted scale
   on the same character. Check no bonuses at 59, no bonus while training,
   correct bonuses at 60, recovery after zoning and relog, safe removal,
   progress to each quality and 3/4/4 identical loose gem combines.
3. Test a previous Heartscale alongside the helm and chest Type 7 augment.
   Check Original stats, Power Source training and return to the chest.
   Try a wrong slot, mixed combine, shared loot, corpse recovery and a
   disconnected claim. Repeat with spell, pet and melee builds. Follow the
   [full trophy checks](../raid-trophies/README.md) and [leveling controls](README.md).

## Verified deployment and public guide

[Production receipt](production.json) · [Wiki receipt](publication.json).
The December 20 local release completed December 21 UTC. The game ran
with no players at maintenance. Verified the stopped backup and 44
reference tables, 15 workers including 12 zones, 325,155 cached definitions,
protected state and the first market refresh before reopening. No client
or launcher release. No LocalDev activation. GitHub marked #122, #400 and
#547 merged. NPC Admin passed 20 unit tests and a frontend build. The
offline map tests passed. The conflicting October site draft #106 is not
part of this release. The other three drafts already have their source
changes in main.

The first attempt reached the market check but the receipt script used an
undefined variable. It restored the prior image and item rows before any
admission. The rebuilt file hash differed. A full comparison by item ID
confirmed all 324,888 records were identical and protected state matched.
The second attempt used the same pinned game image, a corrected receipt
script, a fresh stopped backup and the same closed gateway. Startup market
generations advanced during recovery. For future recovery compare each ID
and payload against the stopped cache, even when the file hash changes.

The retained source is
`E:/EQ_Local_Dev/artifacts/dragonstones-1220/release/paired/wiki`.
Compare it to the adjacent release manifest. To reconstruct in new folders,
apply tools/stage_raid_trophy_wiki.py to a copy of the complete
20261220-prismatic-v1 stage, then tools/stage_type7_wiki.py to that output.
Use the reviewed content ledger with the final source. The Git mirror alone
lacks the full site. Preserve the original stage and test fixtures.

Updated 83 files and added 277 while retaining every previous route. The
943 HTML pages include 192 general gem pages, 100 trophy pages and a new
guide. Updated the Changes comparison, guides, Features, Home, Commands,
recent changes, search, item directory and 49 existing zone pages. The Peak
has its own section in Kunark Raids. Native rolls remain distinct from
Loot Finder table rates. No new client release number or command. The local
tools add no public player surface. The live guide already covered sorting.

Verification passed 27 Python tests, seven release comparisons, the prior
scale guide and five Node suites. The guarded updater passed 16 Linux tests
and rehearsed rollback. Checked 951 HTTPS routes against the manifest, 21
private exclusions, and 64 Chrome layouts on each of preview and production.
No private credentials, per-player data or raw combat logs belong in the site.
