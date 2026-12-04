# Item Attunement · spend all points

The owner confirmed the AA is visible on Palwar and requested one activation that
exhausts every available unspent AA point, without confirmation. This replaces
the one-point activation. The free unlock, General tab, family30202, rank49998 and
SID50001 stay. The existing hotkey activates it directly; no amount entry, second
click, queued activations or confirmation dialog is added.

Snapshot the full unsigned profile wallet, multiply the unchanged per-point
current-level focused-AA XP by that count with an overflow guard, and apply the
existing bounded item advancement. One joined InnoDB UPDATE sets the wallet to
zero, increments both spent and permanently expended counters by the full count,
and saves the item plus pending normal/partial-AA XP. Both counter sums must fit.
The complete saved item and durable counters still guard against drift/replay.
Reject a changed session wallet. Publish memory and AA/item packets only after
acknowledgment. Uncertain writes or publication quarantine; never retry or refund.

Invalid, malformed, level-ineligible, empty or already-final training items and
zero points spend nothing. Valid training spends the entire wallet even when the
item reaches final quality and excess XP is discarded. Partial AA progress stays.
Combat item training retains its original two-argument ABI and spends no points.
There is one database mutation and at most three tier transitions, regardless of
wallet size. Conversion spending remains permanent through AA/class refunds.

## Evidence and pairing

The native fixture failed first with the original three-point wallet leaving two.
It now proves3→0 and55→0 in one update, repeat0 no-op, exact XP multiplication,
maximal wallet/counter fit, overflow/mismatched snapshot refusals, tier overflow,
unchanged metadata and every existing write/publication failure boundary.
The actual generated SQL passes nine disposable MariaDB cases, including late
constraint failure, rollback, stale item/counters, pending session wallet changes,
replay and UINT32_MAX. No player data is used in those tests.

The exact production79fe4d56 predecessor is reproduced before compiling the two
changed native units. The final unsigned-wallet fix reuses the verified unchanged
bulk header/PCH/AA object and recompiles the corrected item unit. Both header
hashes and every retained object are pinned;142of144shipping inputs remain.
`build.py` reproduces the complete final source from scratch in a fresh stage;
`finish_build.py` records this run's checked incremental finish. See build.json.

Signed game2026120401 replaces only the known SID50001/type4 description. Exactly
one text line changes;149assets/URLs, the proxy, catalog, config, release history
and production signing policy remain. The old description is accepted only as a
known preimage. Other text collisions fail. No client binary/reference edits.

**Fully exit EQ and use normal launcher Play before testing the new description.**
A reconnect in an already-running client can retain the previous one-point text.

## Rollout and recovery

Main `346d31975` is deployed on production. All twelve mapped workers run zone
`17ee7fc2` with stable identities across fifteen seconds, zero native/quest/database
errors and open admission. Existing AA ownership and wallet/XP hashes, the fresh
stopped backup, saved-state/market, rules, runtime files, caches and other services
are preserved. Signed game2026120401/channel0102cc8e verifies all150HTTPS files,
including149retained assets/URLs. See [the terminal verified receipt](ops/production-verified.json)
and [hosted verification](client/hosted-verification.json). Existing authorization
covers this update; bulk player acceptance stays open. LocalDev is unchanged.
The updated wiki source has not been published.

Use `python -B docs/releases/item-attunement-all-20261204/ops/control.py ACTION`:
capture, stage, preflight --start, poll status, one activate --start, poll status,
then verify. Never replay activation after an uncertain acknowledgment.

Stage and Docker context are on the verified distinct mounted archive. Measure
1200MiB root space before/after image creation and immediately before admission
changes; preserve a1GiB floor after the fresh stopped archive backup. Hold both
deployment and GM locks. Drain and stop the complete runtime cleanly. Existing
rank49998ownership is allowed; abandoned50001 remains forbidden. Hash all earned
ownership and wallet/XP state after stop, then recheck before code selection,
after boot and immediately before reopening. Preserve saved-state/market, current
compiled contract, rules, caches, runtime files, other binaries and DB/web/tunnel.
Publish the paired text while admission stays closed. Verify all twelve worker
identities twice across fifteen seconds and pin the observed final client channel
to both the manifest and publication receipt.

Recovery requires a reviewed forward release retaining ownership, converted
points, trained items and matching signed text. Do not replay activation, restore
old player snapshots, refund conversions or publish an older client counter.
If publication succeeds but its receipt is uncertain, keep admissions closed and
reconcile exact observed channel bytes and immutable files before continuing.

## Exact player QA

1. Fully exit EQ, press launcher Play, log in Palwar and inspect General → Item
   Attunement. The description must explicitly say all unspent points and no
   confirmation. Existing unlock/hotkey remains usable.
2. Put an eligible item below final quality into Power Source. Record points,
   tier and `#itemxp`, then activate exactly once. No dialog appears; all whole
   points become zero in one update, and item XP follows points×the old per-point
   rate. Partial AA XP remains. The success message reports points actually spent.
3. Activate again at zero: nothing is spent or changed. Repeat with newly earned
   points and an empty/ineligible/final item: points stay. On a valid item near its
   final tier, all points are spent and final excess is discarded as requested.
4. Camp/relog: wallet, permanent expenditure, ownership, metadata and trained item
   persist. AA/class refunds must not recover converted points. Combat training
   remains free. Player training/balance acceptance is still open; visibility on
   the prior corrected release was confirmed by the owner.
