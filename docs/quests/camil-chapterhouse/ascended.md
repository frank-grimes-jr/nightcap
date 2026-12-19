# The Vigil of the Dawn

## [OVH activation](ascended-live.json)

Main bfffdbdfe and dev/test 7cbed5223. OVH replaced the Kunark dragon
release with vigil-ascended-20261219-v1. Verified the stopped backup,
all 37 protected signatures, a single equipped owner with a matched
Vigil receipt, all 324,815 cached item records against the projected
image, unchanged spell cache, all 12 zone workers and gateway reopening.
No player-row rewrite. No LocalDev activation. Owner play checks are open.

The previous binary reproduced exactly before relinking two objects.
The isolated MariaDB rehearsal passed all field, replay, inverse and drift
checks. Two new native/source tests passed on both branches. Four native
Chapterhouse checks passed. The legacy population and dungeon compiler
tests assume Classic 0/50 and fail on the Kunark 1/60 declaration. Both
passed when only era.json was read from 46b8d2ebf. Preserve the live era.

Wiki staging reproduced all 661 predecessor hashes. Only eight pages and
search changed. All five Node suites and 25 of 27 Python checks passed.
The two unchanged Combat language checks still flag QA in the page and
its search record. The paired guide is now public.

## December 19, 2026

The owner requested the existing award and future claims at Ascended quality.
The October 23 installation was a single untiered item. Camil's native claim
bypasses the ordinary armor scripts. A 600,000 offset would exceed the RoF2
item link limit. Keep 990500, its appearance, eligibility, single delivery
receipt and instance data. Task 9800 still describes the same named helm.
Its journal projection and runtime contract stay intact.

Use the fixed Ascended suffix, twice the original stats and a quarter of
the resulting STA, WIS and saves as heroics, rounded up. Type 7, 21 and
22 sockets match Ascended Valorium Helmet 604851. The level-50 quest,
Paladin class and required equipment slot limit the effect. The heal
is a targeted Classic spell with a one-second cast, unlimited uses and
a separate 300-second base cooldown. Superior Healing (9) caps at 600
before modifiers. At one use per cooldown it adds at most two base HP
per second per target over time. Healing bonuses can increase this.
It adds no permanent buff or damage multiplier. Keep the separate
Wayfarer's Oath Epic 0.5, Ashen Compact and cosmetic ornament unchanged.

## Installation and recovery

Pair [the migration](../../../server-mods/sql/2026-12-19-vigil-ascended.sql)
with the zone built from chapterhouse_policy.h, chapterhouse_vigil.inc
via dungeon_service.cpp, and spells.cpp. No new client, quest scripts,
world, spell data or loader. Preserve the current release and validate
its workers, SQL row, shared files, online count and claim ownership.

1. With zero players, block new logins and drain pending connections.
   Stop the game gracefully. Take and verify a full PEQ backup and
   capture protected inventory, receipt and run signatures.
2. In a new MariaDB session set `@vigil_helm_action='apply'` and source
   the migration. Repeating it is safe. SQL changes only item 990500.
3. Start the matching game image. Its supervisor rebuilds shared items.
   Compare the entire cache against the old cache with only the reviewed
   fields changed. Verify all 12 workers, unchanged spells, the owner's
   equipped item and receipt, stable health and protected signatures.
   Reopen admission only after verification.
4. For failure before reopening, stop the game, set the action to
   `rollback` and rerun the migration, restore the previous image, rebuild
   caches and verify again. After reopening, use forward repair. Newly
   socketed augments and cooldowns must survive. Never restore inventory
   snapshots or reset claims.

## Checks

Use tools/tests/test_vigil_helm.py and test_chapterhouse*.py with the native
compiler. Run tools/tests/rehearse_vigil_helm.py on a disposable network-none
MariaDB with items 990500, 990510, 1013317, 604851, 900501, task 9800 and
spell 9 copied from the reviewed predecessor. Check full-row replay, inverse,
drift rejection and the unchanged controls.

## In-game QA

1. Reconnect an existing owner. Inspect the equipped orange Winged Helm
   of the Dawn (Ascended). Check 36 AC, 50 HP, 50 mana, 10 STA, 14 WIS,
   20 MR, 10 FR, 10 CR, heroics 3 STA, 4 WIS, 5 MR, 3 FR and 3 CR,
   and sockets 7, 21 and 22. Check that the wings still display.
2. With Paladin held at level 50 or higher, target an injured ally and
   right-click the equipped helm. Verify Superior Healing, no mana cost,
   no lost charge, and refusal on immediate reuse. Zone and reconnect
   during reuse. After five minutes try again on yourself. Check the
   independent charm timer. Try the helm from a bag and expect refusal.
3. On a separate eligible character with Paladin as a secondary or
   tertiary class, accept The Vigil of the Dawn from Camil Silvermist
   in East Commonlands. Use the West Commonlands Keeper near Befallen
   and complete the [Chapterhouse route](QA.md) through the altar.
4. Return to Camil with a full inventory and clear cursor. Use Claim Helm.
   Free space, retry and expect exactly one Ascended helm. Try a second
   claim after reconnecting. Expect no duplicate. Equip and test the heal.
   A character without Paladin cannot equip or use the click.

## Wiki review

[Release 20261219-vigil-helm-v1](ascended-wiki.json) reproduced the
20261219-kunark-dragon-loot-v1 guide. Apply tools/vigil_helm_guide.py
then tools/winged_helmet_guide.py on a copy of that predecessor to
reproduce the package. Publication updated the Vigil, Equipment, Item
upgrades, Tunnel, Features, Change Log, generated item and Chapterhouse
pages and search. Home contains no individual helm details. No changes
to commands, routes, drop rates, other gear or acquisition. Keep the
October 24 review backlog. No new editorial flags appeared in the
changed pages or search records. The private staging tests needed a copy
of the tracked nginx.conf fixture. All 16 Linux tests then passed without
changing the active configuration. The updater rehearsed rollback, preserved
the protected downloads and kept all five services running. HTTPS matched
all 662 routes including the root. Nine private paths remained inaccessible.
Check the current pointer before any later update or recovery. Owner play
checks remain separate.
