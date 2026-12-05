# Item stat rounding data-only operator · December 5, 2026

Status: **staged operator, not activated**. Offline tests exercise data guards and
failure paths. Fresh environment captures, isolated full-content rehearsal and
post-boot checks are separate evidence. This directory does not authorize a
deployment, main promotion, client publication or player-data restoration.

The operator preserves each environment's current image, all five native
binaries, quests, rules, spell cache, configuration and client publication.
LocalDev remains on `fa851611` / zone `9010d5d`; production remains on `906dbf29` /
zone `17ee7fc2`. There is no image build, image selection or new binary release.
Item state is explicitly `before` or `after`, independent of unchanged image ID.

`item_stat_rounding.FIELDS` is the only field inventory: currently 24 fields
(AC, HP, mana, Heal Amount, Spell Damage, seven primary attributes and all twelve
heroics). The compact capture includes original stat values and independently
calculated canonical full-row before/after SHA-256 values. All 285 item columns,
including damage, delay, effects and percent modifiers, are guarded by those
hashes. All definitions outside the changed set are separately hashed in one
complete primary-key scan. Zero, negatives, native boundaries and preexisting
invalid primary values follow the parent policy unchanged.

The typed native layout is compiled independently for the retained production
and LocalDev source/VFS. The corrected layouts have `sizeof(ItemData)=1332` and
ID offset 440. Seven primary attributes use signed one-byte reads/writes; all
other requested fields use signed four-byte reads/writes. Layout bounds,
nonoverlap, format and paired loader/zone provenance are checked. Rehearsal uses
the **actual environment's unchanged image** to generate its cache, then compares
every active record byte with its original cache. Only actual policy delta bytes
may differ, including when the original database contains invalid primary values.
The withdrawn 1324-byte probe used the wrong base header and must never be used.

## Capture and package

Run these commands from the task worktree. Use a new destination for every
support package, final package, capture and rehearsal. Never overwrite a failed
stage or rerun an activation. The first command only writes an offline support
directory and tests imports with process transports disabled:

```powershell
python docs/items/stat-rounding-20261205/ops/test_ops.py
python docs/items/stat-rounding-20261205/ops/package.py support --destination E:/EQ_Local_Dev/artifacts/stat-rounding-20261205/support-local-v2
python E:/EQ_Local_Dev/artifacts/stat-rounding-20261205/support-local-v2/capture.py --environment local --expected-restarts 1 --output E:/EQ_Local_Dev/artifacts/stat-rounding-20261205/local-baseline-v2.json --items-output E:/EQ_Local_Dev/artifacts/stat-rounding-20261205/local-preimages-v2.json.gz
```

`capture.py` performs Docker inspection, filesystem hashing and SELECT queries
only. It never calls world Lock, starts/stops services, creates schemas or writes
runtime files. Production capture uses an independently copied fresh support
directory on the production Docker host, explicitly `--environment production`.
It authenticates the current retained helper closure and keeps only public item
rows and hashes, native process identities, hashes and service metadata. It does
not export player ownership IDs. Private configuration is parsed only in memory
when an isolated cache loader needs its non-secret runtime structure.

The December 5 initial LocalDev capture refused its historical Docker restart
counter of 1. Read-only inspection found the expected image, healthy clean logs
and stable runtime since `2026-12-05T05:24:56.690993848Z`, with no OOM. Release
review accepted this existing baseline; `--expected-restarts 1` pins it explicitly.
New increments fail, and every controlled release/recovery boot requires zero.
Do not restart a runtime simply to clear a historical counter. Production uses
the default expected counter 0. Retain the failed v1 support directory; create
a v2 directory rather than replacing its source.

Generate **separate LocalDev forward/inverse SQL** from that environment's fresh
preimages with the parent's `tools/rounded_item_migration.py`. Do not substitute
production preimages: existing local content differences are legitimate and
must be preserved. Compress the exact generated strings with gzip. The packager
regenerates both SQL strings and compares their exact decompressed contents.

The package interface requires all inputs explicitly:

```text
python docs/items/stat-rounding-20261205/ops/package.py package
  --destination <fresh-local-package-directory>
  --capture <fresh-environment-baseline.json>
  --preimages <matching-environment-preimages.json.gz>
  --forward <matching-forward.sql.gz> --rollback <matching-rollback.sql.gz>
  --layout <typed-layout.json> --provenance <typed-layout-receipt.json>
  --contract <runtime-contract.json> --contract-proof <current-build-receipt.json>
  --source <full-reviewed-source-commit> --archive <target-host-archive-directory>
```

Use these checked-in provenance inputs:

| Environment | Layout / receipt | Contract / current build receipt |
| --- | --- | --- |
| LocalDev | `balance/item-layout-local.json`, `balance/item-layout-receipt-local.json` relative to this item's evidence directory | `docs/balance/classic-20261204/native/local/runtime-contract.json`, `docs/balance/classic-20261204/native/local/build.json` |
| Production | `balance/item-layout.json`, `balance/item-layout-receipt.json` | `docs/balance/classic-20261204/native/production/runtime-contract.json`, `docs/releases/item-attunement-all-20261204/build.json` |

The production receipt links the current build's retained contract header to
the original Classic contract extraction. The packager records both source
receipts; it does not invent a new binary-build receipt. Fresh package imports
are tested outside the checkout with subprocess transports disabled.

For production, both the final stage and `--archive` must be below the verified,
distinct mounted `/mnt/archive`. Create the archive directory before preparation;
the operator refuses a missing archive or root-filesystem substitute. Copy the
complete package without changing its files. Do not copy secrets, binaries or
player snapshots into the package.

## Rehearsal and maintenance

On the intended Docker host, run `python release.py prepare` from the final
package (`sudo -n python3` on production). This holds the deployment/GM locks,
validates the before state, measures storage and creates one labeled isolated
MariaDB container on a new internal network with no published port. Existing
databases receive only SELECT and public allowlist dump requests. The clone has
`items`, `rule_sets`, `rule_values`, `variables`, `logsys_categories`,
`content_flags` and `zone`; `instance_list` and `discord_webhooks` are schema-only
and verified empty. No player tables are cloned.

The clone executes forward, idempotent forward, inverse and forward again. Each
step verifies all targeted full hashes and all outside definitions. Timings are
saved in `rehearsal.json` and `prepared.json`; review them before scheduling the
maintenance interval. The native loader receives a new SELECT-only user on the
isolated database and the current game image. Its temporary private config is
removed. Cache output is checked byte-for-byte in both directions. Fixture
cleanup checks its unique label and immutable container/network IDs; retained
public dump/cache/log/data evidence stays on archive. Nothing prunes other data.

Root headroom accounts for active DB undo/binlog space plus at least 1 GiB.
Archive headroom accounts for isolated data/index/undo, public dump, stopped
backup, caches and reserve. LocalDev requires the **sum** of both reserves when
its Docker data and archive share the E: volume. Large SQL is streamed from gzip into one MariaDB
connection; it is not placed on argv or expanded onto the runtime root disk.
The actual database container's GNU coreutils `timeout` is verified read-only,
then wraps MariaDB with `--signal=TERM --kill-after=10s 3600s` for both rehearsal
and stopped activation/inverse. This bounds the DB client/session even while
the host is streaming input; killing only the Docker CLI would not establish
that. Continue to observe full-scale timings and retained logs. A failed or
stalled transport remains an uncertain held operation, never permission to
replay SQL or open access.

Only after reviewed preparation and explicit deployment authority, the final
command is `python release.py activate`. Activation requires zero players before
admission changes; it rechecks zero immediately before closing. Production closes
the gateway and waits its existing 125-second drain. LocalDev locks world access.
The prepared runtime generation, worker identities and restart counter are
rechecked after the drain, immediately before stopping.
Both stop the **entire** native runtime cleanly (before the supervisor's forced
exit boundary), then create and validate a fresh private full database backup.
Full backups contain private player state and remain on the protected archive;
they are not repository evidence or a rollback input.

LocalDev's memory-only Lock is paired with an atomic temporary locked boot
configuration preserving original uid/gid/mode. After guarded SQL, saved-state
expiry is calculated immediately before boot, rather than before the potentially
long migration. Whole-runtime restart regenerates the item cache with unchanged
binaries. Expected native expiry, all preserved state-table hashes, exactly one
market rotation, worker identities, all item hashes, native cache, logs and
unrelated services are verified while closed. The original config bytes are
restored while the live LocalDev world remains locked. A durable `opening.json`
receipt precedes admission, and final runtime verification follows it.

Any uncertain failure holds admission. Once opening was attempted, the failure
handler does not stop a potentially occupied runtime. `activate` is never
replayed. A successful release requires `deployed.json`; manual player QA remains
open independently. Reconnect clients to refresh cached item display data; this
change does not publish client assets.

## Recovery boundary

`python release.py recover` is a separate, one-shot, **before-opening only**
inverse. It requires the clean-stop receipt, currently stopped runtime and no
opening/deployed receipt. It takes a new stopped backup, accepts only canonical
before/after hashes, applies the pinned inverse and preserves current player
state. It never restores a database/player snapshot or changes the image/client.
It restarts closed, verifies the old cache and current saved-state/market model,
then leaves admission closed for review.

If LocalDev's original config was restored just before an activation failure,
recovery checks exact current bytes and private backup existence before acquiring
a fresh temporary boot lock. It does not blindly trust an old lock receipt.
Unknown config bytes or unexplained backups fail closed. Opening an audited
recovery is a separate reviewed step; there is no automatic unlock command.

## Verification boundary

The offline suite covers typed 24-field changes/inverse, invalid/boundary stat
preservation, changed and unrelated cache-byte corruption, schema/full-hash
drift, missing records, zero-player gating, ordering of backup/SQL/expiry,
failures before/after opening, fresh recovery, config restoration failure and
no-replay packaging. Imported legacy helpers are explicitly recorded in
`reuse.json`; mutations in those source files require a new review/package.

The requested headless Claude Opus code review was attempted with read-only
tools and no MCP services, but its API connection failed (`FailedToOpenSocket`).
The independent team review found and prompted fixes for recovery after config
restoration, current production Lua log patterns, pre-maintenance configuration
identity and durable POSIX receipt directory entries. No remote action was
performed by that review or by these offline tests.

Wiki impact: operator internals add no player-facing behavior; the parent item
rounding change owns item catalog/guide/release-label updates and publication.
Current-source documentation, CHANGES, status and installed Nightcap skill
maintenance remain the parent release's integration duties.
