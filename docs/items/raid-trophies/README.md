# Raid trophy progression

December 20, 2026 feature candidate from main 894b67622. [All values](stats.md) and
[decision](../../adr/0088-raid-trophy-training.md). No gameplay installation, public
wiki publication or player sign-off. The current single-quality release remains
separate. See [Classic](../classic-raid-augments/README.md) and
[Kunark](../kunark-dragon-loot/README.md) for acquisition evidence.

## What changes

* All 16 Classic and nine Kunark families gain stronger Original stats and three
  trainable upgrades. Every listed passive stat increases at each step. Existing
  loose and socketed copies retain their IDs. No inventory edits or replacement drops.
* Keep level 50 for Classic, 55 for Sathir, Trakanon and Talendor and 60 for the
  six Peak dragons. One active trophy in one Type 22 chest socket. All qualities
  remain individually LORE, including inside bags, the cursor queue and sockets.
  Different qualities can coexist. Native shared bank rules remain.
* Each boss still gives the Original. The existing Classic independent chances
  are 15% on secondary encounters, 25% on dragons and 50% on planar finals.
  Each Kunark trophy has one 20% roll. Retain source eligibility, including
  regular Trakanon in private Sebilis. No Hunt headroom, extra loot rolls,
  boss difficulty, AA availability or global cap changes.
* Remove the trophy to train it in Power Source. Normal combat training costs
  80, 160 and 240 equivalent kills. Use #itemxp. Optional Item Attunement spends
  all unspent AA points at once and discards any excess. A LORE conflict on the
  resulting quality declines the award before any debit. No bonuses in training.
  The Reforging Box, #zoneforge and Consume Item do not accept trophies.
* Finish a quality before inserting the trophy. Saved augment slots store IDs.
  Quality survives extraction and zoning. Do not rely on partial XP surviving
  socketing and a reload. Unsocketed training uses ordinary saved item metadata.

## Balance evidence and limits

[Ghoulheart Opal and Spiteglass Prism](../../../wiki/catalog.json) at Hunt
Ascension each offer 145 HP, 145 mana, two +10 heroics and +10 healing or spell
damage. Emberheart Garnet has the same pools, +10 STR and DEX heroics, +6 ATK
and 2% spell shielding. These retained Classic rewards are opportunity-cost
controls. A trophy cannot add its benefits to a Hunt augment in the same socket.
Heroic STA affects final health, and the healing and damage caps can limit output.
The new numbers are item definitions before character bonuses and caps.

[Archived plans](../../qa/kunark/summit-plans.csv) and
[trials](../../qa/kunark/summit-trials.csv) isolate the previous trophies on a
level 60 Warrior/Cleric/Monk with 3,402 AA spent. Each pair changes only the
trophy on chest 4565+9602. Six dragons, seeds 11 through 15, 900 seconds per
pull, 30 attempts per pace. The figures are old wins, not forecasts.

| Prior trophy | 800 ms | 1200 ms |
|---|---:|---:|
| Empty (control) | 19 | 10 |
| Trakanon's Heartscale (heart) | 16 | 11 |
| Silverwing's Mercy (mercy) | 17 | 8 |
| Hoshkar's Ward (ward) | 18 | 8 |

The old Heartscale added 87 starting HP on this build.
The candidate adds HP and mana across all roles. Classic secondary encounters
reward a specialty. Dragons and planar finals step up the corresponding pools
and stat bonuses. The 55 tank option emphasizes AC and poison resistance.
Phara Dar leads defense, Druushk leads ATK, Silverwing leads healing and
Xygoz leads spell damage at each quality. The hybrid options split that output.
The level 50 Faceless Aegis rune, Heart of Spite heal and Prism refund keep
their original strengths and persistent reuse. No new combat outcomes measured.

## Reproduce and install on a stopped test stack

1. Run `python -B tools/classic_raid_augments.py --check` and
   `python -B tools/raid_trophies.py` from the feature checkout. The catalog
   is config/raid-trophy-tiers.json. Regenerate stats.md with --table.
   Use `python -B tools/raid_trophies.py --sql PATH_TO_NEW_FILE` to generate SQL.
   Apply after the Classic definitions, December 6 four-stat correction and
   December 13 Kunark gear source. The historical Classic installer expects
   older values and must not run again over the upgraded definitions.
2. Compare the target source, release overlays and item schema. Before activation
   require the 25 matching preimages, the 75 free IDs and no references to
   those reserved IDs. Confirm Items:PowerSourceItemXP. Check a stopped backup,
   saved player state, market, corpses and loot receipts. Use the environment's
   supported maintenance procedure. Never kill individual production children.
3. Build matched world, zone and shared_memory from the target's retained source
   plus the changed common and zone files. Apply the generated SQL in a fresh
   MariaDB session. It compares every item column except administrative dates,
   rejects partial families and unexpected effects, and accepts exact replay.
   Rebuild the item cache with that loader. Require 25 changed and 75 added
   records, no other changes. Check the effective LORE flags and training rule.
   Restart with the paired binaries and reconnect. No RoF2 asset or DLL update.
4. Before player access, revert by restoring just the backed-up definitions,
   binaries and cache if needed. After players can acquire tiers, keep all IDs
   and compatible LORE, socket and loader code. Stop new training with a scoped
   forward fix. Never delete earned definitions, rewind inventories or restore
   an older player snapshot.

## Verification and guide

See [offline verification](verification.json). Run unittest from tools/tests
with test_raid_trophies, test_raid_augments, test_raid_augment_custody,
test_raid_augment_delivery, test_remove_item_lore, test_item_xp_native,
test_item_xp_slots, test_item_xp_bonuses, test_item_xp_eligibility and the
other modules in the receipt. Run test_item_xp_awards.py separately.
rehearse_raid_trophies.py takes a schema dump with only Classic IDs 963200
through 963215. It creates a disposable, networkless MariaDB and reconstructs
the nine Kunark items from the December 13 SQL without changing loot.

Use tools/stage_raid_trophy_wiki.py with the complete
20261220-prismatic-v1 source stage and a new output path. The older Git mirror
lacks the full public shell. The script preserves original routes, adds the
trophy catalog to refresh scope and stages all four qualities together.
The source checker reports the expected gameplay changes and differences
from the separate December 20 wiki history and Prismatic branches. The
reviewed revision stays unchanged. Recheck activation, subsequent releases
and the actual source stage before any separate publication.

## In-game checks before promotion

1. At 50, loot Frostbound Pearl from Lady Vox in Permafrost and Cinderfang
   from Lord Nagafen in Solusek B. Check the public Hole's Master Yael.
   Compare credited Raid and Grind at the Eye of Veeshan in Sky.
   Keep ordinary loot and a single eligible trophy roll.
2. At 55, test Venril Sathir in Karnor's Castle, Trakanon in Sebilis and
   Talendor in Skyfire. Verify public and private regular Trakanon.
   At 60, check each named dragon in original Veeshan's Peak. Try each
   trophy one level early. Training and active bonuses must fail.
3. Compare an existing socketed Original and a new loose copy on separate
   characters. Train through all three steps. Inspect #itemxp, relog while
   loose, check quality names and item links, and verify no training bonus.
   Use a disposable character for Item Attunement. A duplicate destination
   on the cursor behind a bag must prevent both the award and debit.
4. Insert and extract each quality, relog and compare against the table.
   Reject a second trophy, a loose chest equip, a pet and a non-chest host.
   Swap among Faceless Aegis, Heart of Spite and Prism qualities, zone and
   relog. Require the 120-point rune, 90 HP heal and 1% refund capped at 50
   with a common 90 to 91 second deadline.
5. Repeat the [Classic controls](../classic-raid-augments/balance/README.md)
   for melee, hybrid, caster and pet builds. Compare empty, best compatible
   Hunt and each quality with identical gear, AAs, buffs and seeds. At 55
   include the three source bosses. At 60 rerun all six Summit dragons at
   both paces, separating first clears from earned repeat trophies. Record
   wins, kill time, low HP, healing, pet contribution and resource depletion.
   Review median speed or healing gains above 5% and unexpected trivial clears.
