# Sale Satchel and confirmed bulk sales

December 17, 2026. Live for owner QA. [Design decision](../adr/0085-sale-satchel.md)
and [production evidence](sale-satchel-live.json). Player acceptance is pending.

## Production release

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
zero weight reduction and standard single-item LORE even with DisableLore.
Keep automatic storage in normal bags. Fill the satchel manually. The server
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

## Automated checks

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
   merchant charge, 200 Giant slots and no weight reduction. Attempt a second
   purchase. Check the LORE rejection. Verify the panel is usable at narrow
   and wide sizes, including slots 1, 40, 41, 100, 128 and 200.
2. Keep ordinary loot in another bag, a loose slot, equipment and the bank.
   With the satchel banked, try Sell All and `#sellall`. Verify no sale.
   Confirm normal Buy, Sell and Done still work. Check the parcel note field.
3. Carry the satchel. Place food, drink, Bone Chips, a focus, an ordinary
   stack, a charged item, socketed disposable gear and a disposable eligible
   formerly NO DROP item inside. Put a test item in slot 200. Use Sort Bags
   and loot matching items. Verify no automatic movement into the satchel.
4. Click Sell All. Verify the quantity, slots, exact breakdown and socket
   warning. Cancel, close, wait 30 seconds and change the last item during
   separate reviews. Each invalidates payment. Repeat with chat, after zoning,
   and with the merchant closed. Verify no confirmation can be reused.
5. Accept one fresh quote. Verify the exact increase, supply retention,
   all unrelated belongings, the next bag and all receipts. Camp and return.
   Check persistent contents, coin, no duplicate payment and no missing items.

## Wiki

20261217-sale-satchel-v1 supersedes 20261217-restora-v1. The release used
tools/sale_satchel_wiki.py against the verified public predecessor. Home,
Features, Commands, Equipment, Tunnel, Recent changes and search changed.
No numeric catalog entry covers Packwell's bag stock. The publication kept
654 pages and 661 files. The deployment tests, public hashes, search and
layout checks passed. The October 24 review backlog and three pre-existing
language failures in Combat and Kunark equipment remain open. Preserve
separate unpublished changes when preparing future guide releases.
