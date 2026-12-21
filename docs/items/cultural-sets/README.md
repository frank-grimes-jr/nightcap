# Cultural armor • December 21, 2026

Main 9b1f719e7 passed automated checks and [image staging](stage.json) on
OVH. See [deployment status](../../status.md). The signed client stays paired.
The [existing recipe catalog](../cultural-armor-catalog.json) remains authoritative.
A successful combine already gives the Ascended piece. This change also
improves existing Ascended copies. Normal copies keep their original stats.

## Progression and costs

Use the lowest approved trivial per output. Mastercrafted is the 485 pieces
at 275 or 335. Of the rest, 236 are Imbued, including unrestricted Cabilis
621191–621202. The remaining 223 are Basic. These are balance categories
within Ascended quality. There are no added recipes, materials consumed,
extra sockets, item names or automatic inventory conversions.

The [planner](../../../tools/cultural_sets.py) weights health, mana and attributes
by position. AC gains respect existing armor weight. Existing higher stats
survive. The [migration rehearsal](plan.json) compares all 285 fields and
checks the inverse and refusal on wrong stats, deity, sockets, triggers or replay.

| Example waist | AC | HP | Mana | Extra conditions |
|---|---:|---:|---:|---|
| Basic Field Plate 602981 | 23 | 35 | 0 | Existing wear rules |
| Imbued Field Plate 623414 | 28 | 60 | 50 | Mithaniel Marr |
| Mastercrafted Luminant Heraldic 623884 | 42 | 90 | 80 | Mithaniel Marr |
| Same Mastercrafted girdle with Peak bonus | 44 | 115 | 100 | Excludes gem and trophy's own stats |

At level 60 with personal Kunark access, a worn chest with an active
Type 22 trophy from any of the six Peak bosses unlocks the additional
benefit on each worn Mastercrafted piece socketed with a compatible Type 7
Prismatic Dragonstone. All four qualities of each qualify. The Dragonstone
may come from ordinary Peak enemies. The boss trophy always remains
necessary. Add 25 HP, 2 AC and 20 mana on mana gear or 4 ATK on other gear,
once per position. Removing a component releases the effect immediately
upon recalculation. The components remain subject to normal socket rules.
Trophy, Dragonstone and set bonuses can coexist.

## Comparison

[Static source sample](sources.sql) from OVH, one observation per distinct
Ascended reward within a group. [Results by slot](comparison.json) come
from compare.py with the tab-separated query result and generated stats.json.
The samples mix classes, slots and specializations. They describe the size of
a reward, without weighting drop rates, special effects, haste or rarity.
They do not establish an upgrade for every class. Static joins alone do
not establish encounter availability or personal access.

| Target | Sample | Mean AC / HP / mana of drops | Mean AC / HP / mana of crafted gear |
|---|---:|---|---|
| Ordinary dungeon | 154 | 11 / 16 / 13 | 24 / 29 / 7 |
| High-end dungeon | 149 | 23 / 53 / 42 | 30 / 50 / 35 |
| Entry raid | 19 | 34 / 121 / 91 | 43 / 87 / 69 |
| Veeshan’s Peak | 10 | 29 / 98 / 151 | 45 / 112 / 87 |

The comparison excludes each side’s gem and trophy stats and all deity
bonuses. Peak includes only four matching slot groups, entry raids seven.
Basic includes plate and preserves strong originals. Ordinary dungeon
loot includes trash drops. High-end raid casters retain a substantial mana
and spell damage advantage. Monitor Basic plate and healer stacking before
raising any more floors. Grade boundaries moved 173 preliminary outcomes,
none in the tested combat kits.

## Set rules and owner QA

[Native thresholds](../../../server-mods/code/zone/cultural_sets.h) cover
615 exact item IDs and 15 faiths. Passive bonuses scale to level 45 and
respect normal caps. Only eligible worn armor in distinct positions counts.
Two wrists count once. Mix matching lines. No bonus for unrestricted or
wrong-faith pieces. No new buff icon or item-link text. Check character
totals before and after a swap.

1. At the West Freeport cultural forge, use a Human smith and recipe
   27826 with an Imbued Diamond. Follow the [ingredient and failure checks](../../releases/cultural-armor-20261221/README.md).
   Confirm one 623414 and hammer 10489 on success. Inspect 28 AC, 60 HP,
   50 mana, 15 STR/WIS, 5 heroic STR/WIS, 15 MR, 15 heal amount and
   10 spell damage. A preexisting 23414 remains 9 AC.
2. On an eligible level 45+ Mithaniel Marr paladin with headroom below
   caps, equip 623414, 623409, 623410, 623412, 623413, 623415, 623417 and
   623419 in order. Subtract the piece stats and derived effects. Confirm
   cumulative +50 HP/mana at two, +15 healing and +10 heroic STR at four,
   +2 HP/mana per tick at six. Repeat with the Luminant Heraldic equivalents.
3. At eight, take nonlethal NPC melee hits. Look for Marr's message and a
   6% roll for 2 HP per level up to 120 before modifiers, 12 seconds between
   successes within the zone. The timer is entity-local. Zone or reconnect
   can reset it. Check seven pieces, duplicate wrists, bags, training slots,
   a different faith, spells, ranged hits and pets. No protection from lethal
   damage. Zone, die, loot and reconnect. Recounts must never accumulate.
4. On an eligible level 60 character in Kunark, use Luminant Heraldic
   Girdle 623884, Shelter 786440 and a chest with Phara Dar’s Aegis 963224.
   Compare against the same gear with that trophy removed, accounting for
   the trophy's own stats. Check the additional 2 AC, 25 HP and 20 mana.
   Repeat using a Deepfire Opal or Trakanon's trophy and confirm zero extra.
   Check a casting build and a melee build on a private run before generalizing.
5. Recheck the 2/4/6/8 breakpoints with Rallos Zek, Innoruuk and a robe
   line. Preserve item counts, augments, appearance, timers and class rules.
   Owner in-game acceptance is pending.

## Guide and test reproduction

Use wiki_update.py with the retained 20261221-loot-filters-v2 source root,
matching wiki/changes directory and a fresh stage path. [Guide review](wiki-review.json).
Run check_trials.py against fixtures.json and trials.json. Trial times are
milliseconds from combat start. Subtract combat_start_ms from proc_ms first.
The match hash includes the fixture and resulting profile. The seed is a
separate matched key. Terminal player HP must be positive for a surviving win.
[Disposable database cleanup](restoration.json) followed export verification.

## Evidence and recovery

On December 21, 2026, verified all 15 previous workers and the original
item cache after building the zone-only image. The previous runtime had one
player online at staging. No automatic restart was scheduled. The private
release is /opt/nightcap/releases/cultural-sets-20261221-v1. Revalidate
stage.json, current main, operator hash, time window, free space, all
preimages and zero occupancy before running the staged operator. It stops
admissions, drains for 125 seconds and takes a full stopped backup.
It checks all 325,155 records by expected cache mutations, market refresh,
protected saves and 15 worker executables. Verify service, live receipt
and independent SQL recapture after activation. Do not replay a used release.

[Build](build.json) reproduces the previous zone before linking the candidate.
[180 native encounters](trials.json) use a separate instrumented December
simulator, Warrior / Cleric / Monk at 60, 3,402 AA actually spent, Silverwing
and Phara Dar, three seeds, two reaction settings. Matched inputs include
gear, augments, buffs and ranks. This is a narrow synthetic regression test.
The first 144 trials compared old stats, adjusted stats, sets, and a Marr
control without Valor in the archived item environment. The other 36 used
the updated trophy and Dragonstone definitions with the final tier plan.
Compare only within a matched group. The controls use the same weapons
and controller. The simulator records attempted healing separately from
HP restored. It omits some client behaviors, including human timing.

Marr won 0/12 before, 7/12 on stats, 10/12 with sets and 10/12 when
Valor was disabled. Two stats-only trials ended in mutual death, one Marr and one Luminant. Neither counts as a surviving win. Median health restored by Valor was 1,080 per full
Marr fight. Fast partial sets also won 6/6. The Rallos Zek sample lost
6/6 with this healing-dependent build. The unchanged kit stayed at 4/12.
These results warrant broader class tests. The Peak pair won 12/12 on
each side. Eight upgrades moved HP from 7,938 to 8,171 including derived
effects, and mana from 6,145 to 6,305. Missing gems, wrong trophies and
lower gems gave identical results with and without the upgrade code.
No broad win-rate or final class-balance claim.

Generate from the original capture with tools/capture_cultural_armor.py
and tools/rehearse_cultural_sets.py SOURCE OUTPUT REPORT. Match plan.json
and the generated catalog. Never derive a new forward from upgraded rows.
Keep the original capture and both generated SQL files private. Rebuild
the zone only and retain world, shared memory loader, scripts, spells and
signed client. Activate the paired zone and item cache on a drained,
stopped game after a verified backup. Check both caches, every worker,
gear, character state, market and saved spawns before opening. A pre-open
failure requires the guarded inverse when forward committed, the earlier
image and a regenerated matching cache. After reopening, check for later
releases and plan a fresh maintenance window. Never restore old player saves.
