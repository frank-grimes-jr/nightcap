# LocalDev combined operator — deployed and verified

See `local-verified.json` for the reopened runtime and the separately recorded
forward completion. Player encounter acceptance remains open.

This is a distinct Windows/compose/world-RPC adapter, pinned to LocalDev image
0d0cec8f and zone a2653757, with candidate9010d5d2. It shares the production
full-row/cache verifier but has its own native image, capture, policy and SQL.

The first production-preimage check rejected two LocalDev definitions. Approved
local preimages preserve the existing click fields on Ascended Ring of Xorbb
610215 and Runed Lava Pendant610338. All2614 approved five-field stat targets
are identical to production. The local policy binds source policy SHA and the
full local-row capture SHA; see migration.json. Local validation does not prove
production click parity; production-fixture sympathetic controls remain relevant.

`control.py capture --output PATH` is read-only and fails on any additional
whole-row drift. `control.py package --destination PRIVATE_STAGE --capture
capture.json --source REF` writes a local package only. No active SQL, image,
config, service or client writes have been performed during preparation.

After parent review/staging, `release.py prepare` requires current full rows,
rehearses the complete content/cache transition in an isolated database, and
builds the zone-only image. `activate` acquires Windows operation locks, checks
GM exclusion and zero players, RPC-locks admission, and stops the full runtime.
A fresh verified stopped backup precedes all content writes.

The old RPC lock is memory-only. Before boot this operator atomically creates a
hash-guarded private original-config backup inside the stopped runtime volume
and sets only server.world.locked to the string "true". No credentials are
printed or copied into repository evidence. It verifies the locked empty world,
unchanged runtime files/rules/services, complete item and cache guards, saved
state, one market rotation and twelve stable executable identities. It then
restores the exact original config bytes while the live world remains locked,
and explicitly Unlocks only after verification. Uncertain failures never reopen.

`recover` never replays activation: only a confirmed stopped pre-opening attempt
is eligible. It takes a fresh backup, uses separate recovery boot-state evidence,
reverses only approved item fields, restores the compatible original image and
stays locked. A partially written config transition with no acknowledged receipt
fails closed for explicit inspection. Never restore old player data.

Current source passes 31 tests, including three Linux permission cases run
separately as UID/GID1000. `boot_config.py` preserves original bytes, owner/group
and mode; its private backup is restored through an explicit root helper. Both
Docker log streams are checked. These corrections followed a real v3 test boot
failure: the older helper made the config root-owned0600, preventing the game
user from reading it before any native process started. The failed v3 package
is retained unchanged; no players were admitted.

The v3 rehearsal passed all324798 cache records before activation. Guarded SQL
was applied after a stopped backup. The forward completion is separately recorded
by `resume_config_repair.py` and `resume_config_repair_v2.py`; it never replays SQL
or restores players. The first completion stopped before metadata repair because
314 noncorpse cache rows approached the native seven-day expiry boundary. The
second requires the exact audited row hashes and unambiguous cutoff, allowing only
the unchanged native expiry behavior on boot. Actual runtime status remains in
the parent `release-status.json`; owner in-game acceptance remains open.
