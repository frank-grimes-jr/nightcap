# East Commonlands trades

December 19, 2026. OVH release commons-market-20261219-v1, main 8dba60cb3.
[Decision](../adr/0086-tunnel-market-rotation.md) · [Verified activation](tunnel-market-live.json).
The gateway reopened at 17:51:06 UTC. No LocalDev runtime or client change.

## Stock and prices

The ten WTS sellers and six WTB buyers in public East Commonlands have two
single-use offers each. On a Kunark world the first era is Classic. The other
offer requires completion of The Road to Kunark. The same character check
applies to auctions, hails, link clicks and the locked catalog read. A Classic
world fills both slots from Classic. The market stays limited to these two eras.
Leave the 16 class merchants, tradeskill vendors, item definitions and loot alone.

| Gear | Trader charges | Trader pays |
|---|---:|---:|
| Classic | 1,000–4,600 pp | 250–1,150 pp |
| Kunark | 5,000–9,800 pp | 1,250–2,450 pp |

[Full list and individual asks](../../tools/tunnel_market.py). The new local
prices replace the seven old auction-derived quotes. Higher asks reserve the
sash, Ykesha sword and late Sebilis weapons for larger purchases. A bid is 25%
of the ask. The spread limits the currency from eight scheduled restocks per
day. Each copy sells once. No permanent merchant sources, charged, stacked,
attuneable or flagged quest items. Verify native merchant resale ceilings
before switching. Check the resulting money supply with actual demand during QA.

The normal item IDs below come from version-zero LocalDev drop and spawn
joins. They exclude raid bosses and custom quality variants.

### gukbottom

1360, 1365, 1401, 2406, 2468, 4403, 5500, 7502, 10141, 10151.

### mistmoore

1409, 10165.

### soldungb

1412, 4407.

### kaesora

5626, 7224, 7225, 7252, 9027, 9028.

### droga

14713, 14714, 14715, 14721, 14722.

### dreadlands

11974.

### sebilis

5161, 7222.

## Runtime and recovery

The world keeps the boot lottery and checks the three-hour deadline every
minute. MariaDB serializes a due rotation with trades on the singleton state
row. A rotation advances the epoch once, changes both items on every trader
and invalidates old links. City finds keep the same NPC, item, price and
remaining quantity across timed rolls. Reopen stale city quotes. Boots still
rotate all stock. The zone coordinator 999500 shuffles traders, voices and
lines at the original 30–55 second auction and 45–80 second OOC intervals.
An exhausted or inaccessible offer stays silent. Zone reloads cannot refill it.

These steps record the transition from the old market. Do not replay activation.
After player activity use a new guarded forward repair. Preserve inventory,
currency and trade receipts.

1. Rehearse against a current content copy and compare the existing procedure
   with the September 21 multi-offer version. Confirm both composite keys and
   the 16 EC actors. Verify character unlocks, current rules and the catalog.
2. Use authorized maintenance, drain players, stop the game and verify a fresh
   backup including routines. Generate forward SQL with
   `python tools/tunnel_market.py` and its inverse with the same command plus
   `--rollback`. Review both before use. Run the forward batch once and stop
   on error. The catalog transaction and routine DDL commit separately.
   Check both definitions and all catalog rows after any interruption.
3. Pair rebuilt world and zone with the catalog, both routines and
   `plugins/living_economy.pl` and `plugins/tunnel_chatter.pl`. Restart the
   game normally and check one new epoch, 20 sales, 12 bids and 10 city finds.
   Confirm the next tick leaves the epoch alone. No cache or client changes.
4. For recovery stop under the same controls, compare the installed candidate
   before applying the inverse, restore matching binaries and plugins and boot
   once. Keep all existing audit, inventory and wallet history. Never replay a
   trade or restore a player snapshot. Check a fresh generation and old catalog.

## Player checks

1. In public East Commonlands on a Kunark server, compare a locked character
   with one that finished The Road to Kunark. Hail Rellan Ridgewalker and
   Harlon Frostbeard. Expect one visible Classic offer versus two offers
   per trader. Compare auction links and exact platinum values against hails.
   Try a copied locked link. No coin or item should move.
2. Buy one with an empty cursor and sell one plain requested copy from the
   cursor. Check exact wallet deltas, cursor, sold-out state for both clients
   and persistence after relog. Reject wrong, modified or multiple copies.
3. Observe both chat channels for a full round. Confirm varied speakers,
   descriptions and prices. Verify empty-zone silence. Save one unused link,
   change zones and return. Check that no early restock occurred.
4. After three hours plus at most one polling interval, compare both lists.
   Check new items for both traders, failure of the old link and one trade
   only when two players race. Check a previously consumed city find stays
   consumed. Confirm class spells and ordinary buybacks behave as before.
5. Compare bid income, sales and loot value across several rotations on
   Classic and earned Kunark characters. Review the platinum sink and demand
   for rare items before any balance sign-off.

## December 19 verification

- `python -X utf8 -B -m unittest discover -s tools/tests -p "test_tunnel*py"`
  passed 69 existing checks including the compiled auction and offer fixtures.
  The new test_tunnel_refresh.py passed two additional checks. The
  `test_living_economy*py` suites passed all ten checks, including the compiled
  transaction failure fixture. The Perl living_economy_quests.t suite passed
  16 checks with the absolute server-mods path as its argument.
- `python -B tools/tests/rehearse_tunnel_refresh.py` used an isolated copy on
  MariaDB 10.11.19. Verified 28 source drops, 32 Classic-only slots, then 15
  mixed generations. Each of the 16 actors reached all 28 items without an
  immediate repeat. The test advances the database timestamp to simulate
  elapsed time. Early and duplicate polls left the epoch intact. Rejected
  unsafe stock, migration replay, rule drift and a depleted eligible pool.
  All ten city finds, including a spent offer, and the synthetic trade receipt
  survived the timed rotations. The inverse restored the exact prior catalog
  and the prior routine filled 42 offers. Aggregate possible payouts range
  from 12,750 to 15,550 pp per mixed rotation if players fill all 12 bids.
  These are limits, not measured player income.
- Private wiki stage in `artifacts/commons-market-1219/ovh-guide/wiki` under the
  main workspace. Reproduced the 661 files of 20261219-vigil-helm-v1
  before applying tools/tunnel_market_wiki.py. Reviewed the whole site.
  Only Home, Features, Tunnel, Recent changes and search differ. No item
  definitions, generated zone or reward values, loot rates, command or
  class-guide changes. All 654 pages built and five Node suites passed.
  Of 24 Python checks, two inherited failures flag QA in Combat and its
  search text. The worktree-inclusive HEAD refresh still reports the
  October 24 review backlog. Keep that ledger and the public site unchanged.
- Both final integration trees passed 71 tunnel checks, ten economy checks
  and 16 Perl assertions. The OVH content copy also passed the 15-generation
  rehearsal and restored the original routine and catalog exactly.
- Reproduced the deployed Vigil zone and world hashes, recompiled the
  affected units and linked both complete binaries. Both passed dependency
  and isolated startup checks. The new image preserves other binaries.
  The two plugins match main. No item or spell cache changes.
- Closed admission and drained at zero players. Verified the stopped gzip
  backup and 40 protected state signatures. The sole boot rotation advanced
  epoch 182 to 183. All 20 sale and 12 purchase prices, one
  offer per era per trader, and ten city finds verified. No extra refresh
  or checked errors in the 65-second stability check. All 15 worker identities
  and the gateway verified after reopening. The receipt records initial
  offers only. Player testing and the natural three-hour boundary remain open.
