# Prismatic scale sources and crafting

December 20, 2026. [Tradeskills guide](https://wiki.nightcapgame.org/tradeskills.html#prismatic)
and [publication receipt](publication.json). The existing materials and all three
recipes work in the content data and loot replay. This is a guide correction.
No new drop, live write to PEQ, cache build, reload or client pairing.

## Production checks

Read-only OVH queries at 17:37 UTC and follow-up checks used expansion 1 and
Zone:GlobalLootMultiplier 4. The installed zone SHA-256 matches the
[archaeology release](../../quests/kunark-archaeologist/production.json).
The native lottery and dragon policy match the
[December 19 dragon release](../../items/kunark-dragon-loot/README.md).
The [original recipe catalog](../../items/classic-prismatic/catalog.py)
and [release](../../releases/classic-prismatic-20261114/production-verified.json)
are consistent with current items and recipes.

| Recipe | Component IDs, one each | Output ID | Name |
|---|---|---|---|
| 96920 | 11602 White Dragon Scales + 10036 Black Sapphire | 9607 | Prismatic Scale of Healing |
| 96921 | 11622 Red Dragon Scales + 10033 Fire Emerald | 9603 | Prismatic Scale of Magic |
| 96922 | 11602 White Dragon Scales + 10032 Star Ruby | 9602 | Prismatic Scale of Dodging |

Checked tradeskill_recipe and all 12 tradeskill_recipe_entries with items.
Kit 17912 has four slots and accepts both ingredients. All three enabled
recipes have no failure roll, no skill or learning prerequisite, no flags,
one Normal result and no salvage. See [tradeskills.cpp](../../../server-mods/code/zone/tradeskills.cpp).
The 12 quality definitions use level 50, augtype 64 and slots 923268.
Red Dragon Scales 81806 and 94071 have the same name but different IDs.
No direct loot path to the three Normal augments appeared in the NPC join.

Checked merchantlist, npc_types, spawnentry, spawn2 and zone. Tessa 999600
has Black Sapphire in slot 17. Della 999609 has Star Ruby, Fire Emerald and
the kit in slots 20, 21 and 32. Both use 100% stock in East Commonlands.
Player coordinates in the guide use Y, X, Z rounded to the nearest unit.

## Drops on fresh spawns

| Source | Material | Calculated chance | Native hits / 20,000 | Most in replay |
|---|---|---:|---:|---:|
| Lady Vox 73057 | White | 89.3% | 17,869 | 8 |
| Lord Nagafen 32040 | Red | 83.6% | 16,699 | 8 |
| Gorenaire 86014 | White | 72.5% | 14,541 | 1 |
| Talendor 91093 | Red | 68.9% | 13,820 | 1 |
| Zordakalicus Ragefire 91090 | Red | 52.2% | 10,346 | 1 |
| Nortlav the Scalekeeper 39205 | Red | 82.1% | 16,370 | 4 |

The first four have ordinary version-zero spawns. Deployed Lady_Vox.pl
and Lord_Nagafen.pl banish ordinary players above level 52. In Skyfire,
Warder_Cecilia.pl summons 91096 on hand-in 24996. Zordak_Ragefire.pl
spawns 91090 on death. See the [public Hole override](../../quests/kunark-hole/README.md)
for Nortlav and the suppressed Echo spawns. Excluded unspawned Fabled
Gorenaire and later-era Melalafen. The raw materials have no equip slots,
extra copies per pick, looter-level restrictions or active content flags.
All six loot tables have link multipliers of one.

Rates measure at least one scale, using the published loot_model.py
drop_probability across eligible pools with the other weights included.
Loot Finder snapshot 820dbcd58be7b0bc agrees on all three Kunark dragons.
Its item detail only covers the Kunark sources for these materials.
[DragonMaterial](../../../server-mods/code/common/kunark_dragon_loot.h)
consumes repeated picks on these Kunark dragons after the first.
The Classic maximum in this sample is not a cap.

[Replay](verify_rolls.py) runs the multiplier loop and weighted lottery
from [loot.cpp](../../../server-mods/code/zone/loot.cpp) in the existing
[test harness](../../../tools/tests/test_kunark_dragon_loot.py).
It uses a seeded RNG, prefiltered items and a counter at AddLootDrop.
It does not create in-game corpses. The production loot event table had
no rows since November 14 in the aggregate check. No recorded player
kills or combines were used as evidence.

## Recheck

Use [pools.sql](pools.sql) with a read-only content session, headerless
tab-separated output and no comments. Recheck the rules, weights, flags,
spawn overrides and quest files before using this dated replay. Retained
fixture under E:/EQ_Local_Dev/artifacts/prismatic-scales-1220/loot.tsv
has SHA-256 f7a57e130fd6bbe7961fab1a86681f4fb66fd53ad13dafeb2e398ba330acfc89.
From the feature root run the following with the retained public wiki.

```powershell
$a = 'E:/EQ_Local_Dev/artifacts/prismatic-scales-1220'
$w = "$a/release/stage/wiki"
python -B docs/ops/prismatic-scales/verify_rolls.py "$a/loot.tsv"
python -B docs/ops/prismatic-scales/check_guide.py $w "$a/loot.tsv"
python -B -m unittest discover -s docs/items/classic-prismatic -p test_catalog.py
python -B -m unittest discover -s tools/tests -p test_kunark_dragon_loot.py
python -B wiki/changes/test_changes.py E:/EQ_Local_Dev/artifacts/wiki-history-1220/release/stage/wiki $w
python -B "$w/check_refresh.py" --repo . --ref HEAD --include-worktree
```

Player checks remain open. On fresh kills inspect Advanced Loot and bags.
Confirm the two Classic dragons at level 50–52, the three Kunark dragons
including the triggered Skyfire fight, and the alternate public Hole source.
A single miss is valid. Buy the gems at Tessa and Della. In the standard
kit try each exact pair, then check that a wrong gem leaves the inputs.
Check one Normal result, one of each ingredient consumed and either wrist
in a compatible type 7 host at level 50.

## Wiki scope

Use the retained source above and compare all 673 files against the adjacent
20261220-prismatic-v1.tar.json before editing. The historical shell and
fixtures still differ from the Git mirror. For reproduction only, apply
[prismatic.py](../../../wiki/changes/prismatic.py) to a separate copy of
the entire history-v1 stage at this revision. It takes the recipe section
from the tracked Tradeskills article, preserves unrelated public material
and regenerates Changes. The comparison test recognizes both contents layouts.
[Guide checks](check_guide.py) compare the real recipe tuples, all five
rates, nine incoming links and search terms.

Reviewed Home, Features, Changes, Change Log, Equipment, Tradeskills,
the tunnel, Classic raid trophies, Kunark raids and Travel. The directory
and search regenerate. The Cleric epic link uses the existing quest guide.
No additional command, catalog, generated item or zone page, release label,
Loot Finder capture, Build Lab, gameplay or signed client change. The
[host guide](../nightcap-wiki.md) covers the protected update and recovery.
