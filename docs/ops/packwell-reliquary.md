# Packwell's Reliquary

December 19, 2026. Live on OVH for player testing. Main b9bf17e69
pairs reliquary-20261219-v1 with signed game 2026121905. Fully close
EverQuest and select Play. The desktop launcher stays on 2026121705.
[Design decision](../adr/0086-packwell-reliquary.md) and
[production checks](packwell-reliquary-live.json).

The earlier zone, world and item loader linked to their exact
control hashes. Preserve the private build directory /tmp/nc-reliquary-60178cea86
and link commands under artifacts/reliquary-live-1219. This release used
the paired common library and both CMake command units. It retains the
223-spawn header, Commonlands market and Satchel loot collection.
The zero-player shutdown, stopped backup, 43 protected checks, 12 zones,
market rotation and reopened gateway passed. The regenerated cache
added 900630 and kept 324,815 existing records byte-identical.
The isolated upgrade preserved settings and the executable. All 151
public files verified. Only the proxy, patch catalog and two skin XML
files changed. Visible player acceptance is still pending.

## What players can do

Bartholomew Packwell in the East Commonlands tunnel (NPC 999225,
merchant 99225) offers item 900630 in slot 24 after the Sale Satchel.
The chosen base price is 100 platinum before merchant adjustments.
The 40 Giant slots have 100% weight reduction. Carry one in a main slot.
Open it normally to store click items, including consumables and
equip-only relics. Move one item or stack at a time. The item loader
preserves LORE and no-drop. Automatic placement, sorting and Sell All
skip this bag. Sell All continues to inspect only the Sale Satchel.

Open **Clickies** in Inventory or type `/clickies` with an empty cursor.
Refresh after changing the bag or using an item elsewhere. The dedicated
window shows six entries per page. A star saves a Favorite. Cycle **Edit**
and use the plus or minus beside an item to edit Travel, Battle, Escape
or Utility. Each is a saved list of shortcuts and they can overlap.
Use submits one click against the current target. Native targeting,
restrictions, quest hooks, shared timers and charges still apply.
Equip-only items must be equipped and clicked normally.

Opening or refreshing records the eligible contents in the character's
Collector's Journal. Only recorded discoveries persist after removal.
Recognized Normal, Polished, Exalted and Ascended copies share credit and
shortcuts. The Journal shows discovery dates. It cannot cast or recover
items. Cosmetic suffixes unlock at 3, 6, 10, 15, 20 and 30 distinct items
(Trinket Hunter, Collector, Curator, Antiquarian, Relic Keeper and
Master of Curiosities). There are no combat, currency or recharge rewards.

## Relic Hunts

The Hunts tab reveals clues. Record each trio in any order, without
turning in items. The second trail and its title require effective era
Kunark or later. Earlier records can count on the next eligible refresh.

| Title | Discovery | Source for QA |
| --- | --- | --- |
| Veil Seeker | Ring of Shadows 10357 | Groi Gutblade, South Karana |
| Veil Seeker | Mask of Deception 2472 | a ghoul assassin, Lower Guk |
| Veil Seeker | Amulet of Necropotence 11646 | Dread, Fright or Terror, Plane of Fear |
| Lakewatcher | Shrunken Goblin Skull Earring 10580 | Grachnist the Destroyer, Warsliks Wood |
| Lakewatcher | Goblin Gazughi Ring 10593 | a sarnak courier, Lake of Ill Omen |
| Lakewatcher | Bracer of the Hidden 11911 | a sarnak legionnaire, Lake of Ill Omen |

## Pairing and recovery

1. Start from the verified satchel-loot-20261219-v1 tree. Overlay the reviewed server files,
   retaining the production 223-spawn `common/dungeon_catalog.h` as detailed
   in [Sale Satchel](sale-satchel.md). Build world, shared_memory and zone
   together. The item loader enforces the two single-bag exceptions.
2. For a fresh installation, drain the realm, stop the game,
   verify a database and cache backup and check Packwell's first 23 offers.
   Apply `eq-solo-gm/scripts/packwell_reliquary.sql` as a fresh MariaDB batch
   without force. The journal DDL commits separately and may leave an empty
   table if a later guard rejects the stock or titles. Verify all original offers,
   slot 24, item properties, titles 995503 through 995510 and sets 102 through
   109. Regenerate the item cache with the paired loader before restarting.
   Verify the item and stock, the player-level `#clickies` registration,
   existing Sale Satchel behavior and the title list. Quest reload alone
   cannot load the native changes.
3. Use the matching x86 proxy 0.14.7-dev, generated launcher catalog and
   Nightcap Inventory and PetInfoWindow XML together. Generate with
   `tools/generate-client-patch-catalog.py`, then build with
   `eq-client-dll/build.bat`. Run `tools/stage_reliquary_client.py` on a
   verified 2026121904 Nightcap skin into a separate staging directory.
   The two input hashes are pinned. Preserve Recall, Safe Fall, Advanced
   Loot and the merchant confirmation. Exit EQ fully before changing
   a test install. No changes to the protected RoF2 client.
4. To retire new sales use `SET @retire_reliquary=1;` in the same session
   before the migration and reload merchant stock. This leaves bags, contents,
   titles and journal intact. After a purchase keep the compatible loader and
   inventory protections. Before any full rollback reconcile owned bags and
   contents under maintenance. Never restore the older broad Sell All.

## Automated evidence

The December 18 build was private. See [historical candidate checks](packwell-reliquary-checks.json).
The Linux build uses the private release copy and its retained header.
The controller tests drive the actual client code with a fake native screen.
The server command tests use deterministic inventory, packets, timers and
storage doubles. The separate MariaDB test executes the real migrations on
empty tables and public stock in a disposable network-isolated container.

- Run `cmd /d /c tools\tests\test_reliquary_zone.bat` and
  `python tools/tests/test_reliquary_storage.py`. Cover bulk swap refusal,
  slot 40, stale instances, timer keys, charge and equip restrictions,
  collection, both titles, era gating, schema conflicts, retry and retirement.
- Run `cmd /d /c eq-client-dll\tests\run-reliquary-tests.bat` and
  `run-advanced-loot-tests.bat` in that test directory. Run
  `verify-exact-client-patch-sites.ps1` against the approved RoF2 image.
  Run `python tools/generate-client-patch-catalog.py --check`. Test
  launcher manifest, installer and preflight with NIGHTCAP_BUILT_PROXY
  and NIGHTCAP_PREVIOUS_CATALOG pointing at this DLL and the prior catalog.
- Run `test_sell_all.py` and `test_advanced_loot_inventory.py` in tools/tests.
  With tools and tools/tests on PYTHONPATH run the unittest modules
  test_remove_item_lore, test_client_merchant_ui, test_advanced_loot_ui and
  test_reliquary_ui.
## Public guide

[Equipment](https://wiki.nightcapgame.org/equipment.html#reliquary),
[Titles](https://wiki.nightcapgame.org/titles.html#relic-titles) and
the [command reference](https://wiki.nightcapgame.org/commands.html)
are live in 20261219-reliquary-v1. [Publication receipt](packwell-reliquary-wiki.json).
Reproduce the 661 files from the private publication source recorded there.
For reconstruction, start with 20261219-vigil-helm-v1, apply the four reviewed
Sale Satchel articles and reproduce the staged 20261219-satchel-loot-v1
manifest. Apply tools/reliquary_wiki.py once. Eight articles, the page
directory and search changed. The item catalog and zone pages are
unchanged. The bags are merchant goods outside the reward catalog.
Keep the October review backlog and both existing Combat language
checks open. No new language flags appeared in changed text or search.

## In-game QA on OVH

1. In East Commonlands try Clickies before buying, then buy from Packwell.
   Verify one Reliquary, price, 40 accessible slots, Giant capacity and
   weight reduction. Try a duplicate and attempt to sell the empty bag.
   Bank it and check that the window offers no usable rows.
2. Place click items in slots 1 and 40. Try ordinary gear, a reverse swap,
   a split stack and a Ctrl bag exchange. Confirm both bags after relog.
   Test loot, automatic stack merges and Sort Bags. Put a separate cheap
   item in the Sale Satchel and confirm only that item appears in Sell All.
3. Open by button and command. With 40 entries, go to page 7. Check long
   names, icons, Favorites, all four overlapping loadouts, pin removal,
   an empty list and refresh. Move a listed item before Use and check the
   stale request fails. Reload the UI with Advanced Loot also open.
4. With a valid target, compare a charged use and a reusable item to their
   ordinary clicks. Check shared and unlinked cooldowns, interruption,
   level, class and equip restrictions. No tab switch may cast a spell.
5. Register duplicates and quality variants, remove them, zone and relog.
   Check the discovery date, preferences and all six suffix thresholds.
   A second character starts with a separate journal and empty shortcuts.
6. Complete the Classic trio above in any order. Check Veil Seeker in
   Titles, no repeat awards, no hand-in and three locked Kunark clues.
   Complete The Road to Kunark, refresh, register the second trio and
   confirm Lakewatcher. Recheck after a full camp.
