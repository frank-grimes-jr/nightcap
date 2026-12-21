# Kunark cultural armor tuning

21 December 2026 · Phase 3 · Level 60 · Ascended to Ascended

[All 944 pieces](catalog.csv) · [Every matching drop, wearer and source](pairs.csv) · [Case totals](summary.json) · [Source paths](active.json) · [Item evidence](comparisons.json)

## What changes

| Target | Direct matches | Base changes | Median AC gap | Median HP gap | Median mana gap |
|---|---:|---:|---:|---:|---:|
| Basic vs ordinary dungeon | 122 of 223 | 57 | +5 to +5 | 0 to 0 | 0 to 0 |
| Imbued vs high-end dungeon | 108 of 236 | 93 | −4 to −1 | −50 to −15 | −35 to −10 |
| Mastercrafted vs entry raid | 139 of 485 | 129 | +30 to +16 | −75 to −30 | −40 to −20 |
| Upgraded vs Trakanon | 28 | Same Mastercrafted items | +29 to +8 | −35 to +5 | −35 to −30 |
| Upgraded vs Veeshan’s Peak | 3 robes | 3 conditional bonuses | +5 to +5 | −7.5 to +92.5 | −65 to +45 |

Each gap compares the cultural item with the median of distinct drops for a legal class and slot, then takes the median over those cases. A positive gap favors crafting. Mana excludes four classes without a native pool. Raw figures exclude set bonuses, augment stats, caps and derived effects. Upgraded rows include only the additional conditional cultural bonus. Drops can have a different socket layout. These are marginal item comparisons. They do not establish combat parity. Clicks, focus, sustain, regeneration, heroics and resists remain visible in the evidence. Some cells have only one peer. Each entry-raid case has just one.

The VP median includes several zero-HP robes with special effects. The stat-heavy Ascended Robe of the Azure Sky (610845) has 36 AC, 295 HP, 300 mana and 150 total resists. The three Mastercrafted robes (624282, 624294, 624306) keep 35 AC, 115 HP and 105 mana on the item. With both materials each reaches 37 AC, 240 HP and 235 mana before the augments' own stats. The target leaves room for the two-piece bonus while preserving the raid robe's resist advantage. No direct VP plate comparison exists. Trakanon supplies the plate chest controls. No high-end estimates were substituted for the remaining positions.

## Selection and tuning

The 13:09 UTC OVH capture reproduced 1,041 successful recipe paths to 944 Ascended items. Require an active source in a Kunark zone, not merely an available Classic zone. The capture links enabled spawns or checked triggers, level, content flags, loot table and pool, positive probability, item eligibility and a positive Ascended roll. The reviewed route array stores output, base, NPC, zone, level, table, pool, spawn, percentage, quality roll and two level limits. The 168 candidate drops include unused controls. Exclude unsupported armor families, Fabled actors, ambiguous slots and inactive alternate dragons. Use the numbered armor model, with explicit named families for untextured slots and separate robes, scale, woven and steelsilk. See the reviewed labels in comparisons.json.

Require the exact slot mask, matching family, an overlapping class and at least one creation combination with a common race and compatible deity. Use the live character-select mask 522239, 13 Classic/Kunark races, 16 stock classes and 273 legal combinations. A single creation class must qualify. Multiclass-only matches are excluded. The craftable count includes pieces without a direct comparison. Of 369 matched by base grade, 279 receive edits. All 575 without a base-grade match keep their item stats. Normal, Rare and Epic pieces receive no edits.

Use dungeon levels 30–50 and 51–60. Promote native Kunark sustain families to the upper dungeon band on lower-level hosts. Count cross-band loot once in the ordinary band unless promoted. The specified entry raid list includes the Chardok royals, Venril Sathir, Drusella and the outdoor dragons. Keep Trakanon and VP separate. The earlier audit mixed in Classic-era drops, used equipment masks and split class sets across dungeon bands. Its counts do not transfer.

For tuning, use each compatible peer ID once, preferring dedicated single-class sustain pieces. Basic closes small gaps with a maximum gain of 5 AC, 15 HP and 10 existing mana. Imbued aims for 93% AC and 78% HP and existing mana, capped at 90 HP and 85 mana for new floors. Mastercrafted aims for 93% AC and 82% pools, with new floors capped at 155 HP and 130 mana. These are design judgments. Existing higher pools stay. On 92 Mastercrafted items with excess AC, exchange up to roughly one fifth of AC for at least 10 HP. Add modest magic resistance where the peer has high combined resists. Avoid adding new mana lines or importing raid effects. See [the exact rules](../../../tools/cultural_tuning.py). No faith threshold, socket type, trade rule, recipe, spell or augment changes.

## Owner gameplay checks

1. On a level 60 human paladin of Mithaniel Marr, inspect existing and fresh Ascended Imbued Field Plate from West Freeport. Girdle 623414 stays 28 AC, 60 HP, 50 mana. Equip helm 623408 and arms 623415 alone. Each gives 39 AC, 90 HP, 80 mana. With the two-piece bonus expect an incremental 78 AC, 230 HP and 210 mana before caps and derivation. Compare Ascended Deepwater helm 604543 and vambraces 604545 from Sebilis at 84 AC, 230 HP and 200 mana together. Check sustain, clicks and focus separately.
2. Compare Luminant Heraldic Breastplate 623887 with Incarnadine Breastplate 604133 from Overking Bathezid on a compatible warrior. Check the new base 86 AC, 155 HP and 105 mana. On a paladin, use Trakanon's Deepwater Breastplate 604544 to check the upgraded chest. Its cultural counterpart should reach 88 AC, 180 HP and 125 mana before augment and set stats.
3. Equip Serene Woven Platinum Robe 624294 on a Quellious Erudite wizard. At 60 with personal Kunark, insert an armor Dragonstone and a Peak trophy. Isolate the additional 2 AC, 125 HP and 130 mana. Zoning or reconnecting must not double it. Remove each independently. Check level 59, wrong deity, a non-Peak trophy and an ordinary stone. Repeat with a Prexus caster and a Cazic-Thule necromancer. Verify the original 2 AC, 25 HP and 20 mana or 4 ATK on other qualifying items.

## QA and release

The original dungeon source check trusted the reported NPC. A mutated source on the Deepwater Helm could pass. Every accepted tuple now matches the reviewed capture. The independent retest rejected 2,184 substitutions. A second MariaDB session attempting to change 601081 while each migration held its 279 row locks timed out with error 1205 in both directions. The fixture returned to its original hash. See lockcheck.py in the private evidence folder.

Reproduce with tools/cultural_tuning.py and tools/rehearse_cultural_tuning.py against the private before/db.json.gz fixture in E:/EQ_Local_Dev/artifacts/cultural-tuning-1221. The same directory retains capture, routes, extraction, creation and native build inputs. Run tools/report_cultural_tuning.py and tools/tests/test_cultural_tuning.py. Reuse the earlier access fixture with test_cultural_access.py --native and run test_cultural_sets.py and test_cultural_armor.py. Compare [rehearsal](rehearsal.json), [build](build.json), [reviews](reviews.json) and [wiki](wiki-review.json).

Use the verified Phase 2 image and cache baseline. Pair the new zone with [forward SQL](forward.sql) and rebuilt shared items. Stop admissions only when empty, drain, stop the game, verify a full backup and compare protected state. Before opening verify exact cache projection, postimages, zone hashes, services, market and saved state. The [inverse](rollback.sql) is for a stopped pre-admission recovery with the previous zone. After reopening preserve all player activity and use a reviewed forward correction. No client change. No LocalDev activation. Owner gameplay acceptance, broad faith checks and matched combat trials remain separate.

## OVH verification

Main 9716349cf reopened at 13:40:23 UTC on December 21 after a verified
stopped backup. No players were disconnected. The 15 workers, cache,
market and 49 groups of protected state passed. A fresh capture checked
1,933 items across all 285 fields. It confirmed exactly 279 changed items
and 681 changed values. The 168 peer paths remained available.
The signed client, recipes and sockets stayed unchanged. See the
[production receipt](production.json). Owner gameplay QA and guide publication remain open.
