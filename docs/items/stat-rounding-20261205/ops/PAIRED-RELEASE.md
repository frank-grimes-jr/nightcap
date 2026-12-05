# Paired contract correction · December 5, 2026

The original data-only LocalDev activation held admission closed after its item
SQL and native cache passed: 58 item predicates in the retained runtime contract
still described the original stats. The other 613 content predicates and all 51
schema predicates passed. This was a genuine native dependency: dungeon entry
executes those predicates and `NightcapDungeon::CacheMatches`, while Lantern
checks 128 armor definitions with its own `CacheMatches`. Changing only Python
acceptance would have left these gameplay systems unavailable.

Do not modify or replay either immutable v1 package. The parent release owns
the guarded LocalDev inverse recovery. It must preserve current player state,
take a fresh stopped backup, restore the original item definitions/cache with
the original image, verify one rotation from the current market epoch, and
remain closed until independently verified. No player snapshot restoration or
automatic reopening is part of recovery.

The replacement is a new **paired zone and item release**, implemented in
`paired_release.py`, `paired_runtime.py` and `paired_package.py`. It includes a
real zone dependency change. It preserves the current production all-points
Item Attunement baseline and the separate LocalDev baseline; world,
shared_memory, UCS, loginserver and client publication remain pinned. The
current typed ItemData layout and loader are unchanged.

## Authored inputs and package interface

The native owner supplies separate environment builds with these proof fields:

```text
baseline.zone
binaries.zone
before_runtime_contract_sha256 / runtime_contract_sha256
before_last_lantern_catalog_sha256 / last_lantern_catalog_sha256
cache_validator_sha256
shared_memory_sha256
item_data_header_sha256
```

The proofs must retain exact source/compiler/link inputs and native regression
results. The operator checks their hashes against the actual zone, validator,
contract and catalog files. `contract_pair.py` independently proves that all
after-contract edits are exactly the captured rounding policy applied to the
original stat literals. It rejects missing changes, protected-field changes,
changed result counts, altered schema checks and altered non-item queries.
`lantern_contract.py` proves that only the original Lantern item stat rows
changed; tasks, activities, NPCs, restrictions and control checks remain intact.

After LocalDev is recovered and healthy, take a **fresh** read-only capture.
Do not reuse the failed activation's runtime generation or restart-counter
baseline. Take a fresh production capture too if any preserved identity changed.
Use each environment's matching public preimages and generated SQL.

```text
python docs/items/stat-rounding-20261205/ops/paired_package.py
  --destination <fresh-package-directory>
  --capture <fresh-environment-baseline.json>
  --preimages <matching-environment-preimages.json.gz>
  --forward <forward.sql.gz> --rollback <rollback.sql.gz>
  --layout <environment-layout.json> --layout-proof <environment-layout-receipt.json>
  --before-contract <original-runtime-contract.json>
  --after-contract <candidate-runtime-contract.json>
  --lantern-before <authored-lantern-before.json>
  --lantern-after <authored-lantern-after.json>
  --zone <environment-candidate-zone>
  --validator <environment-cache-validator>
  --build <environment-native-build.json>
  --source <full-reviewed-source-commit>
  --archive <existing-target-host-archive-directory>
  --image-ref <exact-current-Docker-Config.Image-reference>
```

`--image-ref` is mandatory for LocalDev; provide it for production when its
current Docker image reference is a tag rather than its immutable image ID.
The operator verifies this before maintenance. Production package and archive
paths remain below the distinct mounted `/mnt/archive` filesystem. Build
contexts and caches use that archive; measured reserves include the new zone
layer. LocalDev sums reserves when Docker storage and archive share E:.

The packaged `release.py` is the paired lifecycle. Original support helpers are
retained as `data_runtime.py` with their source hashes in `reuse.json`. No v1
stage is edited in place or reinterpreted as a completed release.

## Required preparation

`python release.py prepare` creates a new candidate image from the exact current
image with **one zone layer**. It verifies ancestry, all five binary hashes,
loader identity, libraries and supervisor validation. It does not select that
image for the active service.

The isolated fixture now includes the complete public table set needed by all
671 content queries, plus loader dependencies and the two public Lantern
control tables. Ownership/run/task-progress/bank/pet/parcel/corpse tables are
**schema-only and verified empty**. The full allowlists are recorded in the
rehearsal receipt and declared in `paired_runtime.py`; no player rows are cloned.

Text dumps can shorten native FLOAT values enough to fail unchanged content
contracts. The failed local v2/production v3 fixture attempts demonstrated this
before any item migration. `public_float.py` now captures DOUBLE-promoted text
companions for only the public allowlist (17 tables / 96 FLOAT fields in the
retained schema). It requires a complete non-null primary or unique key,
rechecks the source after dumping, restores precise values only in the labelled
disposable clone, and requires exact key/value digest equality. Ownership
tables remain schema-only. Companions and hashes are retained with rehearsal
evidence; contract predicates and tolerances are unchanged.

Preparation performs these checks before issuing `prepared.json`:

1. Before-state full item hashes, all outside item definitions, all 51 schema
   checks, all 671 content checks, and the original Lantern checks. The native
   dungeon storage gate also requires its exact 15 InnoDB tables, zero triggers
   and a sufficient default group-concatenation limit.
2. Forward, idempotent forward, inverse and forward SQL, checking complete
   hashes, outside definitions and the appropriate before/after contracts after
   **every** transition. MariaDB remains bounded by its container-side timeout.
3. The candidate image's unchanged native loader generates the after-cache.
   Every cache record is compared against its original record; only the 24
   approved fields' actual delta bytes can differ.
4. The compiled validator runs with no network in the candidate image against
   that exact after-cache. It must return JSON `status: PASS`, `dungeon: 441`,
   `lantern: 128`. It exercises actual `CacheMatches` implementations and the
   additional flags required by the native dungeon consumer.
5. The original live image/generation, rules, runtime files, clients, services,
   before item hashes and cache remain unchanged throughout preparation.

No prepared receipt means no activation. A Python contract projection or generic
cache diff alone is insufficient. The previous native combat simulations remain
scoped combat evidence; they did not cover these catalog admission consumers.

## Activation and recovery

Activation retains the prior lock/zero-player/drain/clean-stop/fresh-backup
sequence. It applies the guarded data SQL, verifies hashes, then selects the
paired candidate image while the runtime is stopped. After boot it checks the
**after** contract and native cache. The four untouched binaries and client
publication remain pinned. LocalDev's image-selector file is separately guarded
so the authorized image-reference change does not relax other publication
checks. Saved-state expiry, market rotation, config metadata, stable workers and
before-opening receipts retain their previous safeguards.

Startup uses one Compose invocation and a 600-second readiness deadline, with
startup-only Compose/inspect/gateway/probe transports bounded by its remaining
time. A
transient Compose unhealthy result may complete only if the same fresh container
generation stays running with zero restarts, no OOM/exit, the exact selected
image/reference and closed admissions. Docker health, the full native worker
roster, listeners, world player count and LocalDev world lock must become ready.
The locked boot config is reverified throughout. There is no restart or SQL
replay in this wait. A startup-ready receipt records the original Compose return
code and the verified generation; all later cache/content/saved-state checks
remain required.

Market rotation is anchored to the unique native world process start, proved
from its exact executable path and binary hash plus `/proc` boot time, start
ticks and clock frequency. The world must start within 600 seconds of the
pinned container generation. The original market verifier still requires
exactly one epoch and rotation within **60 seconds of world start**, with all
price, offer and capacity checks unchanged. The operator captures both times
and the PID/tick proof in `market-world-start.json` (with a recovery prefix
when applicable), and verifies the same container and world again afterward.

Before-opening recovery takes a new backup, applies the guarded inverse, selects
the original image/reference, and verifies the **before** contract/cache. It
leaves admission closed. Recovery is forbidden after opening was attempted.
This is a new immutable attempt, not forward completion of the incomplete v1
activation, and never restores historical player data.

## Offline verification

Run both suites from the task worktree:

```powershell
python docs/items/stat-rounding-20261205/ops/test_ops.py
python docs/items/stat-rounding-20261205/ops/test_paired_ops.py
```

The original suite has 21 tests. The paired suite adds 31 tests covering the real
58/613/51 authored projection, protected fields, unchanged counts, exact Lantern
delta, complete public fixture boundaries, candidate image selection order,
failed consumer checks, paired inverse recovery, delayed startup readiness and
fail-closed handling of OOM/exit/restart/image/generation/lock drift, native
world start evidence, and the unchanged market rotation/epoch/content gates. Native build completion,
full expanded fixture preparation, activation and owner gameplay acceptance are
separate evidence and must not be inferred from these tests.

The separate `test_public_float_db.py` regression creates a fresh labelled
MariaDB container with no network or ports and tmpfs-only data. A plain dump
fails the original coordinate predicate; precision restoration passes it and
reproduces all three complete synthetic table checksums. Composite numeric and
quoted text keys, a non-primary unique ID, NULLs, source drift and unsafe
nullable keys are covered. Only that test container is removed afterward.
`public-float-db-verification.json` retains the exact image and helper hashes.
