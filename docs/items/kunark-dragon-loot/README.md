# Kunark dragon loot · December 19, 2026

**Live on OVH for owner testing.** [Release record](production.json).
Main 429d43c4b contains just the tested dragon patch from integration
006de1ac6. The game release left LocalDev and the client unchanged.
The public guide and Loot Finder are now live. In-game acceptance remains open.

At 15:11:43 UTC, admissions reopened on kunark-dragon-loot-20261219-v2.
The first preflight stopped before maintenance because the earlier Hate
release expected an empty Thought Destroyer timer ledger. The revised check
validated the existing Grind timer and preserved it. Zero players were online.
The 125-second login drain and clean stop preceded a verified full PEQ backup.
All 32 protected state checks matched, including dragon saves, respawn
timers, inventories, dungeon loot, corpses and the Thought Destroyer timer.
The normal market boot advanced epoch 180 to 181.

Verified 43 new weighted rows and three additional Heart containers.
The full set of eligible paths on the 17 encounters matched the rehearsal
before (921) and after (969). One additional spell row reaches all six Peak
dragons. All 12 zone workers matched the new binary and the three other
executables retained their previous hashes. The gateway reopened and the
game passed its follow-up health check without a restart.

## What changes on a fresh spawn

The December 19 content audit found all 47 links on the original 11 public
dragons intact. Several items lacked paths to those tables. A spell-heavy
window can also result from saved Advanced Loot rules and immediate pickups.
The fix leaves those rules alone.

[Migration](../../../server-mods/sql/2026-12-19-kunark-dragon-loot.sql) adds 43
weighted entries in 20 pools, including 21 scroll entries. Item IDs and
weight values below are in the same order. We used nearby Nightcap weights
for ordinary items and lower weights for rare items and spells. The historical
references identify sources only. These numbers are relative weights, not
historical percentages. New entries dilute existing weights and slightly raise
the fill chance of optional pools. No extra gear or spell attempts were added.

| Source | Equipment and quest materials | IDs | Weights |
|---|---|---|---|
| [Severilous](https://wiki.project1999.com/Severilous) | Treasure Hunter’s Satchel in all five pools | 17702 | 9 |
| [Talendor](https://wiki.project1999.com/Talendor) | Treasure Hunter’s Satchel in all five pools | 17702 | 10 |
| [Zordakalicus Ragefire](https://wiki.project1999.com/Zordakalicus_Ragefire) | Red Dragon Scales, Kavruul’s Mystic Pouch, Gauntlets of Fiery Might | 11622, 17701, 11624 | 12 each |
| [Silverwing](https://wiki.project1999.com/Silverwing) | Runestone Maul, Shissar Seance Staff, Sarnak Channeler Staff | 6636, 6668, 6671 | 11, 5, 5 |
| [Xygoz](https://wiki.project1999.com/Xygoz) | Robe of the Spring, Razor Sharp Short Sword, Ykeshan Broad Axe | 1605, 24633, 24618 | 3, 12, 6 |
| [Druushk](https://wiki.project1999.com/Druushk) | Sarnak Channeler Staff | 6671 | 5 |
| [Nexona](https://wiki.project1999.com/Ykeshan_Broad_Axe) | Ykeshan Broad Axe | 24618 | 6 |
| [Hoshkar](https://wiki.project1999.com/Hoshkar) | Shissar Elementalist’s Staff | 6667 | 5 |

Each scroll has weight 1. Severilous gains six, [Gorenaire](https://wiki.project1999.com/Gorenaire)
five and [Trakanon](https://wiki.project1999.com/Trakanon) nine. All six original
[Peak](https://wiki.project1999.com/Vp) dragons including Phara Dar share Wind of
Tashanian. The SQL lists each ID. Existing spell and alternate staff drops
remain. All additions start at expansion 1. The six shared Severilous pools
restrict additions to NPC level 60, excluding the Fabled level 70. Keep the
revamped Peak disabled. Its inactive Phara Dar pool 831 and retired items are
outside this change.

[Quest pools](../../../server-mods/code/common/kunark_dragon_loot.h) and
[single rolls](../../../server-mods/code/common/kunark_single_roll.h) use exact
zone, NPC, table and pool IDs from Kunark onward in version zero. Dedicated
pools give one quest item. For mixed pools, [loot.cpp](../../../server-mods/code/zone/loot.cpp)
consumes a repeated scale, torn book or White Dragon Hide pick without replacing
it. A kill can still miss these materials. A minimum number of weighted picks
does not guarantee that many visible items. Gear, scrolls, wearable Undead
Dragon Sinew, ordinary quality chances and global bonuses retain their own rolls.

The two Trakanon limits also apply to the regular NPC in private Sebilis.
The [bonus](../../../server-mods/code/common/kunark_rewards.h) requires zone 89,
spawn 18439, NPC 89154 and table 331. The Bard summon stays separate. No
changes to instance objectives, chest rewards, other instance bonuses or timers.

## Build, install and reverse

The steps below describe the release procedure. Do not replay activation
against live player data. After reopening, use a forward repair with a new
backup, preserve player progress and account for acquired Hearts. The stopped
backup is retained for disaster recovery only.

1. For an authorized deployment, check current server provenance and the
   candidate branch for other work. Build zone against that exact target,
   including both loot.cpp and spawn2.cpp with the three common headers.
   The private reference link reproduced the deployed zone SHA-256
   `a56af126f200e9482d2b6857038a909a46155bd2c56f2f33681fe17abf705cf3`.
   The deployed binary on that base is
   `9eab98d5c4940bceffd715ce8b6f98618671c51e307dcfa929332a152518537c`.
   This hash covers the production-based build only. Do not replace unrelated
   integrated work with it. There are no item definition, shared cache, world,
   rule catalog, quest, client or launcher changes.
2. Verify expansion 1, multiplier 4 and the original Peak (condition 1 on,
   2 off, including saved public overrides). Check recipe 10061 and pool
   consumers against the audit. Back up and verify the database and binary.
   Close admissions and drain players for coordinated maintenance. In a fresh
   MariaDB client session on the target content database set
   `SET @dragon_loot_action='apply';` then source the migration **in that
   session**. It owns its transaction. Stop on any error. Confirm 43 additions,
   seven rows on recipe 10061 and no other content changes.
3. Install the paired zone build and use the realm's supported maintenance
   restart. A zone process exit on OVH restarts the full runtime. Verify the
   running hash and fresh spawns. Preserve corpses, saved NPC loot, lockouts,
   respawn state and inventories. A quest reload alone cannot apply this.
4. To reverse before reopening during closed maintenance, verify the installed rows and use
   `SET @dragon_loot_action='rollback';` with the same SQL and the prior
   binary. Restart and recheck. This removes only the 43 additions and three
   container associations. Already earned loot stays with players. Upgraded
   Hearts would again be ineligible after reversal. Investigate any drift
   before continuing.

## Automated evidence

- From `tools/tests`, run `python -B -m unittest test_kunark_dragon_loot test_loot_quality_rates test_kunark_classes test_hate_grind test_tradeskill_auto test_tradeskill_stacks`.
  All 37 passed. The native fixture compares 1,000 public and private seeds
  and every bonus boundary. The production-based zone linked, resolved
  libraries and stopped at the expected missing configuration in isolation.
- [Rehearsal](../../../tools/tests/rehearse_kunark_dragon_loot.py) requires a
  disposable network-disabled MariaDB with a tmpfs data directory named
  `nc-dragon-qa-` plus ten lowercase hex digits. Run it with the container
  name as its only argument. Use a clean preimage in peq of the ten tables
  listed in snapshot(), including all pool consumers, every rolled item, the
  restored items, all Heart tiers and recipe 10061. No player data is needed.
  MariaDB 10.11.19 passed explicit mode, repeat, changed-weight rejection,
  forced error after loot insert, ten-table checksum reversal and reapply.
- The extracted native lottery ran 20,000 draws per encounter on the migrated
  rows. All 817 distinct NPC and item pairs appeared. All nine guaranteed
  items occurred exactly once on every applicable kill. All capped materials
  occurred at most once. Counts below are kills with the base item before
  quality and filters. These simulations do not exercise a live corpse,
  hand-in or the client combine window.

| Item | Kills out of 20,000 |
|---|---:|
| Severilous green scales | 13,887 |
| Severilous satchel | 13,105 |
| Talendor satchel | 12,974 |
| Trakanon Heartscale | 4,076 |
| Silverwing Runestone Maul | 13,656 |
| Xygoz Robe of the Spring | 5,204 |
| Xygoz Razor Sharp Short Sword | 14,151 |

## Owner checks on the live release

Use fresh spawns and test characters. Reserve destructive negative combine tests for disposable copies. Record
spawn ID, mode, every corpse page and all tiers. Temporarily disable saved
rules in /advloot, leave automatic pickup off and restore preferences afterward.
Check optional items over multiple kills. One miss cannot establish absence.

1. In Emerald Jungle and Skyfire check Severilous and Talendor for the satchel.
   Check Gorenaire in Dreadlands for Call of the Hero. Each has 16 ordinary
   spell picks plus any configured extra copies. Check at most one of each
   scale, torn book and hide. Confirm ordinary repeat gear is still possible.
2. In Timorous Deep kill public Faydedar and trigger the Druid encounter
   separately. Expect one Pod of Seawater on each. The triggered table gives
   only the Pod. Check public Water Dragon Scales at most once.
3. In Skyfire complete the Zordak trigger. Check one normal Impure Heart and
   optional red scales, pouch and gauntlets. On separate test copies of
   17122, 217122, 417122 and 617122, use Experiment with exactly one
   Pearlescent Seal 24997 and one Swirling Pearl 28059. Expect consumption
   of the two ingredients and bag, one Heart 28019 and acceptance by Omat
   Vastsea. Try a wrong bag, missing component and excess materials first.
   Expect rejection without consumption. Check Suled Dar’s Shade for one
   Worn and Ancient Book (previously 192 picks) and Rithnok for one Soulstone.
   In Swamp of No Hope verify one Swamp Dragon Crystal from 83249.
4. Compare regular Trakanon in public and managed version-zero Sebilis.
   Expect one Tooth, eight gear and twelve spell picks, four 35% sinew
   attempts and one 20% Heartscale chance. A separate roll gives Spirit
   of Khati Sha at 20%, Battlerage Axe at 20% or neither. Never both.
   Finish the instance and verify its separate chest. Trigger the Undead
   Bard version and verify one set of Strings with its own armor pool.
5. Kill all six original Peak dragons. Check the table above, the shared
   spell, one set of green scales on Hoshkar and at most one trophy per
   kill. Keep Phara Dar's original gear and the existing seal requirements.

## Public wiki and Loot Finder

[Kunark dragon loot](https://wiki.nightcapgame.org/kunark-raids.html#dragon-loot)
and the [Severilous filter](https://wiki.nightcapgame.org/loot-finder.html?dragon=94009&sort=rate)
are live in 20261219-kunark-dragon-loot-v1. See [publication evidence](wiki-public.json).
This update followed 20261217-recall-v1. All 661 predecessor files reproduced
before editing. It excludes private travel, Hole, Grind, client and Reliquary
drafts. Thirteen articles, the article directory, search and the JS bundle
changed. Other HTML changes only update the shared asset version. No changes
to static equipment values, commands, zone identifiers or the launcher.

The reader selects the active Peak roster from the public saved conditions,
falling back to the configured defaults. It models the stock Trakanon bonus,
the trophy and quest roll limits, and the ordinary Impure Heart. It includes
six distinct quest summons without inventing static locations or respawn times.
A dragon selection filters and sorts by that encounter's rate for each exact
quality. Different sources can have different chances. Reset clears the
selection. Kunark defaults to level 60. The location display uses half the
variance interval on either side, matching spawn2.cpp.

All 817 base encounter/item pairs from the native simulation appeared, plus
Trakanon's two bonus choices. Each calculated base rate was within 1.18
percentage points of the 20,000-kill sample for that NPC. The public snapshot
had 10,253 items, 514 dragon items across qualities, 17 encounters and 1,236
rates. New captures can change the snapshot ID and catalog size.

For reproduction use a clean copy of the Recall release source. Apply
[the guide script](../../../tools/kunark_dragon_guide.py) to its wiki directory,
then overlay the nine files in source_sha256_lf from this checkout's wiki.
The public build retains the newer Kunark templates. Do not publish the
older main mirror alone. Private source and manifest are retained in
artifacts/kunark-dragon-fix-20261219/publication under stage/wiki and
20261219-kunark-dragon-loot-v1.tar.json. Base future publications on this
verified source. Run check_refresh.py with the actual source and local edits.
The October 24 source review backlog remains open.

Five Node suites, 53 Linux checks and the static page, URL, bookmark and
numeric catalog checks passed. The old long Kunark equipment instruction
was split. Two pre-existing language checks still flag Combat and its
search entry. Those words are unchanged. Chrome verified the new controls
and 12 public layouts. HTTPS checks covered 662 site routes, 514 dragon
details and eight private exclusions. Publication rehearsed the inverse
and verified private downloads, service identities and configuration.

For rollback, first verify the current release, reader hashes and active
data. Use the existing guarded wiki updater with the retained Recall package
and an unused release name. Restore the two prior reader files only with
the refresh idle and its lock held. The private release directory
/opt/nightcap/releases/wiki-kunark-dragon-loot-20261219-v1/reader-before
contains the exact originals. Run the service and verify the resulting index
and details. Avoid reverting a newer reader or pointing to a pruned snapshot.
The timer, web configuration and game remain independent.
