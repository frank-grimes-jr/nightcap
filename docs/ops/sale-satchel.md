# Sale Satchel and confirmed bulk sales

December 21, 2026. Stack priority and slot-one collection are live on OVH. [Stack priority checks](satchel-stacks-live.json). [Design decision](../adr/0085-sale-satchel.md)
and [production evidence](sale-satchel-live.json). Player acceptance is pending.

## Stack priority on OVH

December 21, 2026. For both automatic NPC loot paths, BuildPlan in
`server-mods/code/zone/advanced_loot_inventory.cpp` calls MergeStacks on
ordinary inventory first, then on the first-slot satchel. FillEmptySlots
tries the satchel before ordinary space. This keeps supplies out of Sell All
until carried stacks are full. Existing items stay where the player put them.
Keep the same metadata checks, classic auto-equip, manual bags and single
transaction for the whole drop.

The previous planner failed the 7 + 6 case in
`tools/tests/advanced_loot_inventory_fixture.cpp`. Run
`python -B tools/tests/test_advanced_loot_inventory.py --root . --output inventory.json`
from the checkout. The MSVC fixture with database and inventory doubles
passed both routes, splits, incompatible items, stale rows and insufficient
space. `tools/tests/test_sell_all.py` and `tools/tests/test_reliquary_zone.bat`
passed separately. No game session or reconnect was tested.

The private Linux build reproduced the zone hash in the
[cultural tuning receipt](../items/cultural-tuning/production.json) exactly.
Replacing only the planner object linked zone
`7b40f28740ea74fd7bddef76227fc9490d2bbde8bc4297631822870060d20fea`
with all libraries resolved. Private build inputs and checks are under
`artifacts/satchel-stacks-20261221`. The independent SS-03 review covers
the fixture only.

[Live receipt](satchel-stacks-live.json) for main b45489c65. The zone-only
image extends the cultural tuning release and retains the Trakanon change.
No players were online at the stop. The deployment and GM locks covered the
125-second drain, clean shutdown, stopped backup and supervised restart.
Recheck the full dump and paired files under
`/mnt/archive/nightcap-satchel-stacks-20261221-v1`. The archive was mounted
separately with more than 10 GiB free. Retain the operator under
`/opt/nightcap/releases/satchel-stacks-20261221-v1`.

All 15 worker executables, both caches, signed channel, 49 protected state
groups and saved zones verified. The retention check accounted for all 305 expired
zone records. The market advanced from 207 to 208 with a
stable first refresh. Logins reopened at 01:03:46 UTC December 22.
For recovery after admission, drain and back up current progress first.
Select the prior image from the receipt under maintenance, verify state,
market and the previous planner, then reopen. Keep all earned inventory.
Never replay the sale or restore an older player database.
No SQL, cache regeneration, quest reload or client update. The December 19
BagWR migration below belongs to the original rollout.

### Owner checks

1. In East Commonlands put Bartholomew Packwell’s Sale Satchel in the first
   general slot. Keep a partial stack of Bone Chips in a regular bag. Loot
   Bone Chips from decaying skeletons using Advanced Loot, then repeat with
   classic auto-loot. While the stack has room, only that stack should grow.
2. Leave space for one chip in the regular stack. Start a partial stack in
   the satchel. Loot more chips. The first fills the ordinary stack and only
   the rest enter the satchel stack. When both are full the next chip starts
   a new satchel stack. Fill the satchel and verify overflow goes to free
   regular space. Camp and return to verify the exact totals.
3. Move the satchel to slot two and repeat. Its contents must stay unchanged.
   Check that Packwell’s Reliquary stays manual and a manual pickup goes to
   the cursor. Preview Sell All and cancel. Ordinary stacks must stay out of
   the quote.

The [verified public wiki](satchel-stacks-wiki.json) covers Home, Advanced Loot, Equipment, Inventory,
Features, Changes and Recent changes. Commands, Tunnel, item and zone
pages and merchant prices have no new rules. Static source 5e6e15208 on
`codex/satchel-stacks-public-1221` reproduces the library release plus ten
changed outputs. Preserve the retained line endings for the catalogs,
simple.css and build-lab.js. The HTTPS check matched 967 files and the home
alias. The guarded publisher rehearsed rollback and preserved both timers,
protected downloads and service identities. Apply the stack rule when
merging later wiki work. The crafting and Trakanon drafts remain separate.

The older wiki mirror on main also has the bag wording. Its full link test
still fails. An independent link scan found the same 58 missing targets
before and after the edit across 626 pages. The 960-page publication had
zero broken links. Use the published source tree for future releases.
The refresh checker also flags the separate library and Trakanon histories.
Keep the existing ledger until those differences are reconciled.

## December 19 update (original collection order)

OVH satchel-loot-20261219-v1 from a55c4a7ee supersedes
commons-market-20261219-v1. The control linked to the exact prior zone.
All 42 protected checks matched after the stopped backup and restart.
The native cache matched a one-byte change over 324,815 items. All
15 workers, the new market epoch and reopened gateway verified. Retain
the link command under artifacts/satchel-loot-20261219/zone-link.json
and the private worker directory /tmp/nc-satchel-loot-5d71e77358.
The [Reliquary](packwell-reliquary.md) shipped separately afterward.
Keep its placement exclusion when changing the first-slot loot path.

Pair the zone compiled against the live Commonlands market release with the
guarded sale_satchel.sql upgrade and the regenerated item cache. No client
change. With admissions closed, zero players and the supervised game stopped,
verify the backup, item 900629, Packwell stock and receipts. Only BagWR should
change from 0 to 100. Check the complete item cache against a projection that
changes just that byte. Verify player and market state before reopening.
Before admission, recovery pairs the prior image with the exact reverse field
change and regenerated prior cache. After activity, preserve inventory and
sale receipts. Never replay a sale or restore a character snapshot.

NPC corpse loot enters through corpse_advanced_loot.cpp. The inventory planner
in advanced_loot_inventory.cpp fills matching stacks and then empty slots in
the satchel before using normal inventory. Classic auto-equip still runs first.
Manual cursor pickup, full-inventory handling and the transaction remain intact.
Quest grants, conversions, trade returns and Sort Bags continue to skip the bag.
Move any valuables out before confirming a sale.

## Original December 17 production release

The owner authorized main and live testing for this release. Gameplay source
2fefc0b20 is on main. Build from the December 16 release tree, include
the current tunnel merchant and expedition files and retain the production
dungeon_catalog.h overlay for HateSpawnSourceSQL and 223 Plane of Hate
spawns. See [the retained header delta](../releases/quick-buff-20261112/retained-native-overlay.patch).
Replacing that header with the unmodified Git copy breaks the full link.

On OVH, sale-satchel-20261217-v1 rebuilt world, zone and shared_memory.
The private cache rehearsal preserved 324,814 existing records. The release
closed admissions, drained pending sessions and rechecked zero players.
A clean whole-game stop preceded the verified database and cache backup.
The new item, stock and receipt table were installed together for startup.
Checks covered all prior items, the new 200-slot LORE bag, unchanged spells,
player inventories, currency, progression and all 15 native workers before
admissions reopened. The old handler must stay retired.

Signed game 2026121704 updates only the merchant XML relative to 2026121702.
It preserves the Safe Fall proxy and catalog, the rest of the 150-file
inventory, patch history and desktop channel. 2026121703 was a private
candidate superseded before publication. Never ship it.

## Player behavior

Bartholomew Packwell in the East Commonlands tunnel (999225, merchant 99225)
keeps his 22 current offers. Slot 23 sells Sale Satchel 900629. Its **base**
price is 100 platinum before merchant adjustments. It has 200 Giant slots,
100% weight reduction for contents and single-item LORE even with DisableLore.
Use the first general inventory slot to collect compatible NPC loot automatically.
In other general slots, fill the satchel manually. The server
rejects selling the bag itself, a missing bag or multiple carried satchels.

With a merchant open and an empty cursor, the lower-right **Sell All...**
button and bare `#sellall` open the same 30-second review. It gives physical
unit and occupied-slot counts, skipped slots, exact coins and a warning for
socketed items. A charged object is one unit. Fixed resale remains 1 platinum
per unit. The ordinary rate uses BuyCostMod with rounding per stack. The
payout is added once in combined denominations. Food, drink, spell components,
item-valued focus reagents, containers, hunt rewards, evolving items,
unpriced items and other ineligible goods stay put.

## Integration and recovery

- Pair `eq-solo-gm/scripts/sale_satchel.sql`, the rebuilt shared code, cache
  writer, world and zone with the current release overlay. Refresh all
  translation units that include the changed Client class. Back up first,
  check Packwell and item references, run SQL in a fresh batch session without
  force and rebuild the item cache before normal supervised startup. Verify
  the new LORE definition and all old cache records. A merchant reload alone
  cannot install the item or the handler. No changes to client binaries.
- Generate `uifiles/nightcap/equi_merchantwnd.xml` with
  `tools/client_gameplay_assets.py` and the existing proxy hook. Package
  through signed launcher delivery after the server is safe. The previous
  server still executes inventory-wide sales even with the new XML. The
  live server makes the old button safe too. Restart the client through
  Play. The generated XML from the installed default measured SHA-256
  `685836966cc66261a10eb4ee0711fdb6076eada9228d06e6933a649520656951`.
- Only a matching response for the same character session and merchant may
  commit. Server-side checks include current parent, slots, instance data,
  eligibility, refreshed spell supplies, payout, expiration and wallet.
  One non-retried InnoDB transaction saves individual receipts, removes the
  exact rows and adds payment. An uncertain result quarantines the session.
  Check current state and `nightcap_satchel_sales` by owner and sale UUID.
  Metadata follows inventory column order from color to GUID with custom
  data in hex. Never blindly replay a sale or restore old player snapshots.
- To retire the offer, set `@retire_sale_satchel=1` in the same session and
  run the migration. Keep the definition, owned bags and receipts. Disable
  the command or deploy a safe forward fix if needed. Never roll back to
  the broad sell-all handler. The earlier bag pricing script is historical
  and its 22-row stock guard will reject this layout.
- To redeploy, recheck item references and stock before activation. Once
  the table exists, preserve its receipts even if the offer is retired.

## December 19 QA

The native transfer fixture runs the actual planner with inventory and DB
doubles using 200-slot ranges. It covers Advanced Loot, classic auto-loot,
matching stacks, partial overflow, slot 200, manual placement, missing space,
stale parents, incompatible items and non-loot grants. The isolated MariaDB
trial checks new and owned copies, unexpected weight, repeat application and
200 sale receipts. CalcCurrentWeight ran in the private QA worker with all
200 slots occupied, in positions 1, 2 and 10. The bag keeps its own weight.
A control relink matched the live zone byte for byte. The candidate linked
and reached the configuration check without connecting to a game database.
The visible RoF2 client and in-game acceptance are separate.

## Original December 17 checks

Compiled the nine touched C++ translation units independently with Clang
against the December 16 build tree, including the current Kunark tunnel header.
No full server link or boot was performed. The loader permits 200 slots.
RoF2 uses one unsigned byte for BagSlots and serializes all 200 subindices.
The largest existing stock bag has 40 slots. The actual native window layout
at 200 needs in-game verification.

From the checkout, with the local build dependencies and Docker available,
run these against a disposable MariaDB using LocalDev schema definitions.
The tests never write to LocalDev game tables.

```powershell
python -B tools/tests/test_sell_all.py --sale-sql transaction.sql
python -B tools/tests/test_sale_satchel_storage.py --local-schema --sale-sql transaction.sql
python -B tools/tests/test_advanced_loot_inventory.py --root . --output advanced-loot.json
```

The real command fixture passed cancellation, timeout, replay, stale values,
same-price replacement, inventory scope, supply, wallet and failure checks.
The isolated MariaDB test passed installation, collision rejection, retirement,
reinstatement, rollback, receipt and owner checks. A full 200-row sale credited
150 platinum for 600 units and preserved the next bag's first slot. The loot
fixture excluded empty satchel slots and partial stacks. Merchant layout,
free trade and LORE regressions passed.

## Outstanding live QA

1. Use a disposable character in East Commonlands. At Bartholomew Packwell,
   verify 22 previous offers plus Sale Satchel. Buy one, verify the actual
   merchant charge, 200 Giant slots and 100% weight reduction. Attempt a second
   purchase. Check the LORE rejection. Verify the panel is usable at narrow
   and wide sizes, including slots 1, 40, 41, 100, 128 and 200.
2. Keep ordinary loot in another bag, a loose slot, equipment and the bank.
   With the satchel banked, try Sell All and `#sellall`. Verify no sale.
   Confirm normal Buy, Sell and Done still work. Check the parcel note field.
3. Carry the satchel. Place food, drink, Bone Chips, a focus, an ordinary
   stack, a charged item, socketed disposable gear and a disposable eligible
   formerly NO DROP item inside. Put a test item in slot 200. Use Sort Bags
   and verify it leaves the contents alone. With the satchel first, kill
   a decaying skeleton in East Commonlands. Take Bone Chips with Advanced
   Loot and classic auto-loot. Check a partial stack, a fresh drop, slot 200
   and overflow. Check weight before and after. Move the bag to slot two
   and repeat. Only the first position collects loot. Manual clicks use
   the cursor. Move valuables out before confirming any sale.
4. Click Sell All. Verify the quantity, slots, exact breakdown and socket
   warning. Cancel, close, wait 30 seconds and change the last item during
   separate reviews. Each invalidates payment. Repeat with chat, after zoning,
   and with the merchant closed. Verify no confirmation can be reused.
5. Accept one fresh quote. Verify the exact increase, supply retention,
   all unrelated belongings, the next bag and all receipts. Camp and return.
   Check persistent contents, coin, no duplicate payment and no missing items.

## Wiki

December 19 review covers all article sources and generated routes. Equipment,
Advanced Loot, Features and Change Log explain the new behavior. Home, Commands
and Tunnel already describe the merchant and link to Equipment. The bag has
no entry in the reward catalog. Acquisition, price, commands and zones stay
the same. The private package passed staging. Separate public website publication remains pending.

### December 17

20261217-sale-satchel-v1 supersedes 20261217-restora-v1. The release used
tools/sale_satchel_wiki.py against the verified public predecessor. Home,
Features, Commands, Equipment, Tunnel, Recent changes and search changed.
No numeric catalog entry covers Packwell's bag stock. The publication kept
654 pages and 661 files. The deployment tests, public hashes, search and
layout checks passed. The October 24 review backlog and three pre-existing
language failures in Combat and Kunark equipment remain open. Preserve
separate unpublished changes when preparing future guide releases.
