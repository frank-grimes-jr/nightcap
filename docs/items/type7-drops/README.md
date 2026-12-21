# Type 7 drops for Classic and Kunark

December 20, 2026. Pair with [raid trophies](../raid-trophies/README.md). [Catalog and zones](catalog.md) · [Design choice](../../adr/0089-type7-drops.md)
· [Offline evidence](verification.json). See [Dragonstones](dragonstones.md) for the integrated release and open player checks.

## Supply gap

The [read-only survey](survey.sql) on OVH at 19:10 UTC found 35 Type 7-compatible
item IDs from positive static paths in 21 zones. Fourteen were unique to Veeshan's
Peak. No result included the charm bit. Outside the Peak, only Suspended Wurm
Blood had a requirement below 20, and it came from Skyfire. Required level alone
does not tell you when a player can obtain an item.

These are bounded spawn and loot joins, including expansion and content flags
and a specific check on Peak conditions. Other conditions, event scripts, quests,
merchants, crafting, private populations and actual killability require separate
checks. The host survey tests definition coverage only. Nightcap previously tuned
[nine stock families](../classic-prismatic/README.md) and added three crafted
Prismatic scales for eight armor positions. All remain available under their own rules.

## New drops

Every eligible corpse has one independent chance after dungeon cleanup, trophies,
ornaments and Hunt rewards. A regular kill has a 2% chance. A rare or raid flag
raises that to 6% even if both flags are present. A name alone gives no bonus.
The global multiplier of four does not repeat this roll. At 100 ordinary kills,
expect two gems on average and a 13.3% chance of none. About 0.96 of the two
will fit accessories. Adjust rates only after observing real leveling times.

Use version-zero spawns in 50 Classic and 24 Kunark zones, including ordinary
instances with eligible spawn points. Current expansion 0 permits Classic only.
Expansion 1 permits both. Other expansions require review. Exclude campaign
memories, pets and swarms, temporary summons without a spawn point, queued
corpses, merchants, high custom NPC IDs, noncombat classes and bodies, invulnerable
or aggro-immune enemies, and spawns that opt out of global loot. Use normal
client or client-owned kill credit and existing corpse rules. A failed attempt
also consumes this corpse's roll. Check all four definitions before awarding.
The live check of expansion-filtered spawn records found possible sources in
51, 63, 63, 60 and 19 areas respectively. Counts overlap.

| Enemy level | Gem | Minimum equip level |
|---|---|---|
| 1–14 | Dewcut Quartz | 1 |
| 15–29 | Coppervein Jasper | 15 |
| 30–44 | Stormcut Jade | 30 |
| 45–54 and all higher Classic enemies | Starfall Sapphire | 45 |
| 55+ in Kunark | Deepfire Opal | 55 |
| Original Peak population, one in four successful rolls | Prismatic Dragonstone | 60 |

* Shelter, Pursuit and Insight share 48% for charm, both ears, face, neck,
  shoulders, back, both rings and waist. Bastion and Embers share 32% for head,
  arms, both wrists, hands, chest, legs and feet. Precision, Ruin and Renewal
  share 20% for range, primary and secondary, including shields.
* Require a visible Type 7 socket on compatible gear. No new sockets. Keep
  weapons with Type 4 only, ornaments, chest trophies and Hunt augments separate.
  Meet both the gear and gem level requirements to receive the bonuses.
  Never award bonuses from loose gems. Ammunition gives no item stats.
* Item IDs 186400–186447 use the standard quality offsets of 200000, 400000 and
  600000. Native AddLootDrop makes the quality roll once. December 20 ruleset 1
  gives 68% Original, 20% Polished, 5% Exalted and 7% Ascended. The rates follow
  the server rules. Inventory:AllowMultipleOfSameAugment was false.
* Use the loose gem in Power Source with Items:PowerSourceItemXP enabled and
  check #itemxp. Finish a quality before insertion. The socket saves the ID and
  can lose partial XP. Use safe removal with no distiller. The Reforging Box
  also accepts identical loose copies in groups of 3, 4 and 4. No new command.

## Balance checks

The defensive, melee and caster paths compete for each socket. The maxima
below choose the best stat separately at each position and assume one Type 7
socket in each of 21 positions. These are raw additions, before caps, buffs,
heroics and class adjustments. They are neither realistic loadouts nor a
guarantee about gear with multiple sockets. No new procs, focus, heroic stats,
sustain effects, cap increases or boss changes. Crafted Prismatic armor scales
retain stronger combined pools and their Ascended focus.

| Quality | HP | AC | Healing or spell damage |
|---|---:|---:|---:|
| Level 1 Original | 145 | 18 | 0 |
| Level 45 Ascended | 900 | 80 | 95 |
| Level 55 Ascended | 1,135 | 98 | 160 |
| Level 60 Ascended | 1,280 | 106 | 160 |

The level 55 Ascended mana maximum is 1,210 and the ATK maximum is 135.
Measure legal multiclass builds in play. Keep gear, trophy, buffs,
pet commands, encounter seed, rotation, AA allocation and starting resources
fixed within each pair. Compare empty sockets, attained gems and existing
Prismatic or dropped alternatives. Record actual AA spend, socket counts,
healing and damage after caps, time, deaths, mana, pet share and downtime.
Include a leveling melee build in Unrest, a caster and pet build in Lower Guk,
and a level 60 Warrior/Cleric/Monk in Sebilis and the Peak. See the matched Peak controls in the release report.

## Build and activation boundary

1. Run python -B tools/type7_drops.py --check from the feature checkout.
   Use --check --sql PATH_TO_NEW_FILE for a fresh migration. The same catalog
   generates common/type7_drops.h and catalog.md. Rerun without --check to
   regenerate those two files. Run python -B -X utf8 -m unittest
   test_type7_drops test_item_xp_slots from tools/tests. Rehearse with
   tools/tests/rehearse_type7_drops.py and an items schema dump containing
   only 963200–963215 as unrelated controls. The script starts an isolated
   disposable MariaDB 10.11 with a minimal loot reference table.
2. Recheck the exact target and the survey. Confirm all 192 IDs and names are
   free, including orphan references in character, pet, market, corpse, loot,
   merchant and crafting data. Reserve these IDs from bulk tier regeneration.
   Stop the authorized test runtime using its supervisor and take a verified
   backup. Apply in a fresh session. The installer rejects partial sets, foreign
   names, static loot references and any unexpected column except admin dates.
3. Build the matching zone, world and shared_memory from the target source
   including common/item_instance.cpp. Rebuild the item cache with this loader.
   Verify 192 additions and no equipment, rule or loot table writes. Restart
   the matched runtime and reconnect. No client or DLL change. This branch
   includes the earlier trophy source. Its migration is separate.
4. Before player access, restore the scoped backup, binaries and cache together
   if needed. After acquisition, disable new awards in a forward fix and retain
   the item IDs, socket handling and training support. Never purge earned items
   or rewind player inventories.

## In-game checks

* Try gnolls in Blackburrow and orcs in Crushbone, undead in Unrest, frogs in
  Lower Guk, skeletons in Kurn's Tower and level 55+ frogs in Sebilis. Record
  actual victim levels and flags. Check the level transitions and the Classic
  cap. Compare a public zone and an eligible private run. Check pet kills,
  suppressed loot, a summoned enemy, a merchant and a campaign control.
  On raid kills verify existing rewards can coexist with at most one new gem.
* Use test fixtures for Intricate Wooden Figurine 35001, Earring of Bashing
  1538, Cloth Cap 1001, Cloth Wristband 1009, Velium Round Shield 1044 and
  Simple Recurve Bow 47353. Verify visible sockets first. Test both ears,
  rings and wrists, charm, shield and range. Reject a wrong group, Type 4,
  20, 21 and 22, loose wear and duplicate insertion into the same item.
* Confirm correct bonuses after zoning, relog, swap and safe removal. Check
  the level gate. Train an Original through Ascended, verify #itemxp and no
  training bonuses. Reforge loose identical copies and reject mixed designs.
  Check trade, advanced loot and corpse recovery without duplicates.

## Player guide

Run tools/stage_type7_wiki.py with the complete private trophy wiki stage and
a new output path. That stage extends the December 20 Prismatic source. The
game branch's older wiki mirror lacks the full public site. Keep the existing
refresh baseline until publication review. The release adds a guide, 192 gem pages, links from 49 existing
zone pages and the item directory. See [publication checks](publication.json). The loot finder explains the independent roll. Its static table
percentages stay intact. Check the separate publication receipt before assuming the public version.
