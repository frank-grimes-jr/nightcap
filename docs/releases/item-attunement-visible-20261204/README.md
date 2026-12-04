# Item Attunement visibility correction

The owner reported that Item Attunement was missing for Palwar on production in
the original RoF2 client. The original release's server/client hashes were valid,
but its tests did not exercise the native AA window's enumeration and tab lookup.

RoF2's list routine scans rank keys 0 through 49,998. Rank 50,001 was never looked
up. The routine also indexes tabs by AA type minus one: type 3 selects Class,
whereas type 1 selects General. The correction uses rank 49,998 and type 1.
Family 30202 and all four signed string IDs 50001 remain. Unlock cost, one-point
conversion, item eligibility, XP rate, permanent expenditure and cooldown behavior
are unchanged. No client download, content migration, rule or cache rebuild.

The protected client SHA256 is
`2a8702ad9f722704f01355c0750be7d6f164a8b9c9128ba0cf286ea32b405b0e`.
`tools/tests/test_item_attunement_list_native.py` verifies the actual instruction
bytes and executes the list loop boundary, tab indexing and class predicate in an
isolated x86 fixture. It never starts or modifies the protected client.

Recorded red output: `rank=50001 enumerated=0 tab_word_offset=14 PAL=1 WAR=1 cost=0 title_sid=50001`.
Recorded green output: `rank=49998 enumerated=1 tab_word_offset=0 PAL=1 WAR=1 cost=0 title_sid=50001`.
Controls prove 49,999 and 50,001 are excluded, 49,998 is scanned, and the stock
General and Class XML controls are List1 and List3. This is a native-code
regression proof; visible in-game acceptance is still open.

Production read-only checks found no old-rank ownership, new-rank saved history or
catalog/first-rank/next-rank collisions. The operator repeats both ownership guards
before maintenance and after the authenticated game stop. It refuses the code
switch if either allocation acquired an owner. After a new-rank unlock, recovery
must retain a compatible catalog; do not restore the old image or player snapshots.

Build baseline is the currently deployed Classic balance zone `a9f55235`, not the
older `cc1dfc09` release. The unchanged AA unit must reproduce that exact binary.
The correction changes one of 144 native link inputs; all other inputs, compiled
dungeon contract, dependencies and current client channel remain paired.

## Rollout

Main `5c382efc` is deployed on production. All twelve workers map zone `79fe4d56`
with stable identities across fifteen seconds and zero native, quest or database
errors. Admission is open. The fresh stopped backup, saved-state/market, rules,
runtime files, caches, other binaries/services and signed channel are preserved.
See [the verified receipt](ops/production-verified.json). The existing main/server
authorization covers this correction; owner visible purchase/training QA stays open.

Run `python -B docs/releases/item-attunement-visible-20261204/ops/control.py ACTION`:
`capture`, `stage`, `preflight --start`, poll `preflight`, then one
`activate --start`, poll `status`, and finally `verify`.

V1 preflight refused its measured disk gate after constructing the exact candidate
image; it never changed admission or game services. V2 stages on the mounted
archive, reuses that pinned image with complete binary/dependency/crypto checks,
and measures 1200MiB root headroom before downtime plus a 1GiB post-backup floor.
The failed private stage is archived with all file hashes retained. No global
Docker pruning or unrelated file cleanup.

Activation holds deployment/GM locks, closes admission, waits for players to drain,
stops the whole runtime cleanly, takes a fresh verified archive backup, checks
zero old/new owners while stopped, selects the candidate, verifies preserved state
and the single market rotation, checks twelve workers and reopens admission.
Client publication is a guarded no-op. Never replay activation after an uncertain
acknowledgement. Inspect receipts and live service state; hold admission closed
for a separately reviewed forward continuation if necessary.

## Exact player QA

1. Reconnect Palwar, open the AA window, reset filters and turn Recommended off.
   General must show **Item Attunement**, level 1, cost 0, with its existing text.
2. Unlock the rank. Make Hotkey must work. With an eligible item in Power Source,
   activate once: one unspent point becomes item XP at the agreed current-level
   focused-AA rate. Verify progress with `#itemxp` and the same-zone item name.
3. Activate again: no real cooldown, one further point spent. Empty, invalid,
   final-quality or level-ineligible items and zero points must spend nothing.
4. Camp and relog. Ownership, remaining points and trained item must persist.
   AA/class refunds must not refund converted points. Keep the original release's
   tier carry, final overflow and combined-build balance QA open.

Original RoF2's existing primary-class17 chassis restriction is separate from
Palwar's PAL/WAR/MNK list failure. This fix does not publish the private Hailstone
preview or claim its visible QA.
