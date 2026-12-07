# Master Yael loot audit — December 6, 2026

**Restore the encounter's acquisition route, not its loot definitions.** Fresh
public SELECTs show that LocalDev and production retain identical Master Yael
loot, item tiers and relevant rules. No loot-table, item-stat, augment-rate or
rank change is indicated. Do not add duplicate loot rows when restoring NPC39138.

## Retained ordinary loot

NPC39138 `Master_Yael`, level56, points to loottable11768. That table contains
three pools, each with probability100, multiplier1, mindrop1 and droplimit1:

| Pool | Selection | Weight within pool |
|---|---|---:|
| 19014 | Earthshaker5667 | 33% |
| 19014 | Serpent's Tooth7257 | 33% |
| 19014 | Idol of the Underking14762 | 34% |
| 23339 | Loam Encrusted Robe1644 | 50% |
| 23339 | Brell's Girdle2742 | 50% |
| 23340 | Fusible Earthen Ore2449 | 100% |

These are weighted mutually exclusive selections **within each pool**, not six
independent item chances. All six entries have item multiplier1, charges1,
disabled_chance0, NPC/trivial minimum and maximum levels0, expansion bounds−1
and no content flags. Pool19014 equips its selected item on the NPC; the other
two do not. No acquisition/quality rank gate is attached to these rows.

The Hole version0 uses ruleset1. Its effective `Zone:GlobalLootMultiplier=4`
causes four selections from **each** pool: four weapon/idol selections, four
robe/girdle selections and four ores, totaling12 ordinary items per fresh loot
generation. Repeated selections can produce duplicates, including four copies
of an item. This follows `NPC::AddLootTable` and `NPC::AddLootDropTable` in
`server-mods/code/zone/loot.cpp`; it is existing server-wide policy, not a Yael
restoration bonus. Keep it unchanged. Coin is rolled once from1210–8008 copper;
the item multiplier does not multiply that cash roll.

## Existing tier conversion and item values

All five wearable base rewards have their existing +200000 Polished, +400000
Exalted and +600000 Ascended definitions. Fusible Earthen Ore has no equipment
slots or tier copies and remains a quest item. `NPC::AddLootDrop` rolls each
eligible ordinary item once against the effective rules:

| Result | Current probability |
|---|---:|
| Normal | 68% |
| Polished (`LootTierRareChance=2000`) | 20% |
| Exalted (`LootTierEpicChance=500`) | 5% |
| Ascended (`LootTierLegendaryChance=700`) | 7% |

The rule units are1/10000. The tier replaces the selected base item; it is not an
additional item. No new tier roll, duplicated tier loot entry or guaranteed
Ascended reward should be added. Base and upgraded ordinary rewards currently
have required/recommended levels0. Their actual class and slot masks remain
intact in the capture.

Preserve the current tuned and corrected item definitions. Examples: Normal
Loam Encrusted Robe has AC9/HP20/mana80/Spell Damage10, and its tiers have
HP30/40/50, mana110/135/160 and Spell Damage15/20/25. Idol HP/mana progresses
20→30→35→40. Earthshaker remains damage37/delay70 and Serpent's Tooth13/27 at
Normal quality. Rebuilding these from a historical website would erase existing
Nightcap tuning. No ordinary attributes, heroic stats, effects or rounding
policy changes are recommended.

## Underfoot Sliver already has a separate award hook

`config/classic-raid-augments.json` and generated
`server-mods/code/common/raid_augment_sources.h` map zone39/NPC39138 to
Underfoot Sliver963203 with a15% roll. The current definition exists identically
in both environments: AC6, HP40, required/recommended level50, type22,
chest-only slot mask and native LORE handling. It is single-quality, with no
new per-rank or per-tier variants.

`NightcapDungeon::PrepareRaidAugment` in
`server-mods/code/zone/dungeon_service.cpp` runs during eligible death handling,
after ordinary loot preparation. It uses the existing one-roll marker and
adds at most one Sliver. Public routing rejects nonzero instance IDs/versions,
owned pets/swarm/mercenaries, queued corpses and Campaign; managed routing
separately requires a credited Raid objective. The award is not an ordinary
SQL lootdrop and is not multiplied by `GlobalLootMultiplier`. The shared corpse
and entitlement handling remains unchanged. Level50 is the augment's equipment
requirement, not a newly introduced boss drop rank requirement.

**Do not insert963203 into loottable11768 or its drop pools.** That would create
another award route, bypass the existing single-roll boundary and potentially
multiply awards. Restore the existing public NPC identity so the maintained
hook can run. Do not substitute the Guardian of the Seal or managed Hole finale
Irslak for Yael.

## Historical corroboration and limits

The community-maintained [Project1999 Master Yael page](https://wiki.project1999.com/Master_Yael)
lists the same six-item composition and33/33/34 and50/50 weighted pools. This
corroborates familiar old-zone loot; it is not authority to replace Nightcap's
current quantities, item stats, timing or encounter abilities. It calls the
zone Hole-era, added June2000, rather than original launch content.

Historical sources disagree about the ore's exact release phase. This audit
does not resolve that historical timeline; the current Nightcap table explicitly
retains it without an era gate. Preserving the existing ore is narrower than
inventing a new restriction during encounter restoration. Modern Legends-derived
lists were not used to add alternate gear. No historical Death Touch behavior
is proposed or restored.

## Evidence and validation

[loot-public-capture.json](loot-public-capture.json) contains public NPC identity,
full loottable/lootdrop entries, selected item fields, relevant rule values and
Hole ruleset assignment from both environments. Its SHA-256 is
`b8cc55bdc61baf6841c84c6adf6777cc29c06b4653407c98d4025fd005ba58dc`.
The environment datasets compare equal. Capture timestamps are UTC; the review
date above uses the owner's America/New_York timezone. The queries read no
character/account records and performed no writes. They are separate SELECTs,
not a locked multi-table snapshot; selected item fields are not a full item
rollback image.

Recommended restoration validation: preserve NPC39138→loottable11768, assert
these exact three table entries and six drop entries remain unchanged, verify
the five complete equipment tier families and Sliver definition, then test a
fresh public spawn and player-entitled corpse. Expect12 ordinary items under
the present multiplier and at most one separately rolled Sliver. Exercise
duplicate/restored-corpse rejection and confirm no extra SQL augment award.
An individual kill failing the15% roll is not evidence of a broken hook.

This audit made no gameplay changes. It does not establish live player loot
acceptance, refresh a runtime cache, or authorize power retuning.
