# Kunark equipment and progression review

December 13, 2026. Read-only direct loot audit of the isolated QA copy using the December 13 LocalDev gameplay data. No stat, loot or custom-content changes. The private output includes Kunark-gear.html and Kunark-gear.csv under artifacts/realm in the kunark-catalog-20261212 checkout.

## What is reachable on paper

There are 1,142 base equippable item IDs before default spawn conditions. Applying the default conditions and spawn entry filters leaves 1,122 IDs on 16,882 distinct zone, NPC and item paths across 26 Kunark zones. 226 also appear under the Classic zone filter. Treat edits to those IDs as potential changes to Classic. The source is the public version-zero zone catalog, not a list of observed kills.

The drop roll in server-mods/code/zone/loot.cpp uses offsets 200000, 400000 and 600000. The copied rules give Polished 20%, Exalted 5% and Ascended 7% on eligible rolls. The remaining 68% stay Normal. Missing higher versions fall back to base. The unusual 7% versus 5% ordering merits review against actual in-game drop frequency before tuning. The 800000 series of dedicated epic rewards is separate.

Of 1,122 bases, 1,061 have all three upgrades. The remaining 61 have no tier copies. They include 30 jewelry-type items, 11 potion-type items, tools, torches, instruments and click items. Inspect Selo’s Drums of the March, Solist’s Icy Wand and Sathir’s Wand individually. Do not bulk-generate upgrades for utility items. Among complete families the audit found no decreases in HP, mana, Healing Amount, Spell Damage, AC, ATK, weapon damage, haste or the four sampled heroics. No off-five changed positive HP, mana, Healing Amount or Spell Damage values were found. Preserve original attributes and ordinary stats.

## Progression signal

These are Ascended definitions. The comparison uses items whose lowest listed source NPC is level 56 or higher and whose required level fits the era. The three-boss row is a separate sample. Stat columns are medians among items that provide a positive amount, not averages across a character or a full loadout.

| Pool | Items | HP | Mana | Healing | Spell damage | With ATK | With focus or worn |
|---|---:|---:|---:|---:|---:|---:|---:|
| Classic | 155 | 60 | 60 | 25 | 20 | 9 | 12 |
| Kunark outside Veeshan’s Peak | 114 | 70 | 70 | 15 | 10 | 1 | 7 |
| Veeshan’s Peak | 131 | 260 | 240 | 20 | 20 | 21 | 21 |
| Venril Sathir, Trakanon and Talendor | 44 | 80 | 100 | 20 | 15 | 1 | 4 |

The peak skews the aggregate. The default spawn conditions select VeeshanNew (1), with VeeshanOld at 0. The selected pool includes 34 Aged items. Phara Dar 108048 is level 70 on placement 20038 with Aged Sword of Rile 69408 in the loot table. Decide which encounter set belongs in the first Kunark release before changing reward strength. Inspect key access, quest dependencies and simultaneous spawn behavior. The alternate Phara Dar 108510 is level 66 with 191,500 HP, compared with 681,000 on the level 70 variant. Do not combine both sets.

Only one of the 245 high-level Ascended items gains ATK on the last step, while 112 gain weapon damage. Healing improves on 81 and spell damage on 98. ATK alone is not melee throughput. Verify damage per delay, procs, class eligibility, dual wield, haste stacking, caps and focus level limits against complete builds. Among the three bosses 40 of 44 items lack both a focus and a worn effect, but 28 have clicks. All 16 reviewed Ascended Trakanon drops lack both. Review those first, especially class armor, while preserving useful clicks.

## Bulk QA order

1. Compare original and newer Peak spawns, loot, key and quest continuity on private copies. Select one baseline and rerun the catalog before balancing.
2. Compare legal Classic carryover, Kunark dungeon, initial raid and Peak equipment on the same tank, melee, caster, healer and pet builds. Include actual AA spend, socket legality, healing under interruption, sustain and time to kill. Compare passive and activated effects separately.
3. Review pre-Peak healing, mana preservation, spell haste, defensive coverage and melee rewards by slot. Inspect the unscaled utility outliers separately. No blanket increase to spell damage or ATK is justified.
4. Complete quest, merchant, recipe, augment, scripted and global loot routes separately. The audit does not include them. Resolve six earlier LocalDev Ascended click differences before relying on parity. Run client and encounter acceptance in batches on the isolated realm.
5. Keep global release locked. A future production QA window needs explicit scope, paired binaries, content and caches, rollback and a verified release policy. Existing personal progression cannot turn on Kunark for one player while the global ceiling stays Classic.

## Method and limits

Use a content-only snapshot. The private scripts active.py, active-audit.py, summary.py, metrics.py and report.py retain the December 13 input and report generation. Use the routes0, routes1, items0 and items1 TSV files produced by active.py for the regression check. The earlier unnumbered TSVs do not apply default spawn conditions. Query version zero, expansion 0 or 1, matching public spawn entries, positive chance, multipliers and probability, default condition threshold and exact filter, NPC level ranges and unflagged era ranges. Follow spawn2, spawnentry, npc_types, loottable, loottable_entries, lootdrop, lootdrop_entries and items. Use item IDs below 200000 with positive class and slot masks and itemclass zero, excluding arrows and augmentations. Treat any unavailable default condition as excluded. This is a conservative static sample, not a protocol test or a proof of attainable drops. Time windows, triggered spawns, faction, player-level restrictions, NPC scripts, explicit content flags, world events, item storage, equipment legality and actual drop probability still require independent testing.

The local audit does not publish or change gameplay. No public wiki release for this work. Review player guides, release labels and generated item and zone pages with the eventual release.
