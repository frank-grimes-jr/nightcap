# Master Yael release operations

LocalDev/test installation completed through release-local-v3 and passed a
separate verification invocation; see [test receipt](../local-verified.json).
The first two attempts remain retained with their refusal/recovery evidence.
The production package can be sealed for review, but
the CLI intentionally rejects production preparation/activation. Production
promotion was authorized by the owner and completed with the separately reviewed
[production operator and receipt-chain gate](PRODUCTION.md). The local CLI still
rejects production; it is not a general-purpose deployment entrypoint.

## Narrow delta and preserved state

The package replaces only the zone binary, using the independently reproduced
current direct-heal binary as its baseline. Exactly one of144 link inputs changes
(`dungeon_service`);143 inputs remain byte-identical. The three new database rows
are public spawngroup9310000, its39138 entry and spawn2 ID9310000. The compiled
guard prevents Yael in every nonzero instance. No new quest script, cache,
world/shared_memory executable, client payload or rule change is needed.

Keep the current corrected item definitions, all ordinary loot and the existing
Sliver hook. The generated SQL guards the current NPCs, loot and managed Hole
rows. Full SHA256 fingerprints of every row outside the approved scopes in all
three modified tables are captured before preparation and checked throughout
activation and independent verification. `SHOW COLUMNS` must match the captured
schema. Float columns use DOUBLE-promoted row hashes; text guards are binary.
Existing native content contracts, complete item policy, AA catalogs, cache
hashes, world/client/runtime files, saved player state and market guards remain
unchanged. No old player snapshot is restored.

## Recorded inputs and commands — do not replay completed stages

Run from the current restore-yael checkout. First commit the reviewed feature,
tools and operators; use that complete40-character commit as `SOURCE_COMMIT`.
The sealer rejects working-tree/source drift. Each attempt needs fresh paths;
never modify a sealed stage or replay activation.

Historical read-only capture before v1. This helper pins the previous runtime
identity and must not be used as a current capture after this deployment:

```powershell
python -B docs/quests/master-yael/ops/capture.py --environment local --output artifacts/master-yael/ops/local-runtime-before-v1.json
```

Offline seal after the native and SQL rehearsals pass:

```powershell
python -B docs/quests/master-yael/ops/package.py --previous E:/EQ_Local_Dev/_worktrees/direct-heal-channeling-20261206/artifacts/direct-heal-channeling/ops/release-local-v2 --predecessor-pin 1b61e7148cc56520088e53fb1ad430b62f6bbbd069e02c7fe12710bf889a77ee --capture artifacts/master-yael/ops/release-local-v2/recovery-capture.json --zone artifacts/master-yael/native/v2/local/candidate/zone --native-receipt artifacts/master-yael/native/v2/local/build.json --source SOURCE_COMMIT --archive E:/EQ_Local_Dev/_worktrees/restore-yael-20261206/artifacts/master-yael/ops/runtime-local-v3 --output artifacts/master-yael/ops/release-local-v3 --before artifacts/master-yael/local-before.json --sql-package artifacts/master-yael/local-package-v2 --rehearsal docs/quests/master-yael/local-sql-rehearsal.json --placement docs/quests/master-yael/placement.json --geometry docs/quests/master-yael/native/geometry.json
```

The compiler is rerun offline during sealing. Its entire afterimage and both SQL
files must match. The pinned rehearsal must show roundtrip, loot-drift, partial,
saved-before and saved-after cases. The sealer also pins placement to native
geometry evidence and the native patch to the committed three-line instance
guard. It copies authenticated helpers from the current release, not an older
workspace mirror. `capture.py` never invokes an old installer entrypoint.

After root review, create only the fresh archive directory named in the manifest.
Then run the **sealed** operator, with the actual returned manifest hash:

```powershell
python -B artifacts/master-yael/ops/release-local-v3/release_operator.py prepare --stage artifacts/master-yael/ops/release-local-v3 --manifest-sha256 MANIFEST_SHA256
```

Preparation builds a candidate image from the exact current image with one
zone-binary layer. It checks world/zone/shared_memory/ucs/loginserver hashes,
dynamic libraries, native startup contract and image ancestry. It makes no live
SQL, selector or service change. Its prepared receipt pins the image, baseline,
item policy, outside-spawn hashes and SQL rehearsal.

Before activation, fetch branch tips and use the sealed `binary_release.ancestry`
function to write a new exclusive authorization JSON for the manifest's source
and environment`local`. This verifies the source is reachable from the current
remote`test` tip. Pin that file's SHA256 and prepared.json's SHA256, then:

```powershell
python -B artifacts/master-yael/ops/release-local-v3/release_operator.py activate --stage artifacts/master-yael/ops/release-local-v3 --manifest-sha256 MANIFEST_SHA256 --prepared-sha256 PREPARED_SHA256 --ancestry artifacts/master-yael/ops/local-ancestry-v3-refresh.json --ancestry-sha256 ANCESTRY_SHA256
python -B artifacts/master-yael/ops/release-local-v3/release_operator.py verify --stage artifacts/master-yael/ops/release-local-v3 --manifest-sha256 MANIFEST_SHA256 --prepared-sha256 PREPARED_SHA256
```

Authorization evidence expires after15minutes. It is ancestry evidence, not
permission to override a player-count, storage, runtime-drift or manual-QA gate.

## Activation and failure behavior

The LocalDev installer holds the retained lifecycle locks, requires zero active
players, closes admission, drains and cleanly stops the game. It takes and
verifies a **full stopped database backup** before selecting a candidate image
or executing SQL. Saved-state/market hashes, runtime generation, native/cache
hashes, AA and corrected item contracts must still match. The boot lock prevents
startup admission from reopening prematurely.

Only then does it record `spawn-sql-started.json`, apply the hash-pinned forward
file once, and verify the complete three-row afterimage, protected rows and
outside hashes. It never creates a cache. It selects the candidate image,
starts once, verifies the closed healthy12-worker runtime and player-state
preservation, permits only the reviewed market rotation, restores the boot
configuration and reopens admission. A separate invocation verifies the receipt
chain and current process generation.

Any failure after admission handling holds the runtime appropriately and writes
an exclusive held receipt. **No automatic SQL inverse, repeated start or backup
restore occurs.** A failure after SQL may leave the three rows installed with
the game held; inspect before any recovery. The rollback SQL is retained for a
separate current-state review and refuses unexpected saved/timer state. Do not
run it after public play merely because a prior rehearsal passed.

Storage retains the existing conservative binary release reserves: root at
least1200MiB plus three measured zone sizes and128MiB; archive full measured PEQ
data/index size plus512MiB and two zone sizes. Shared volumes require the sum.
The isolated SQL rehearsal is already complete; no production fixture or cache
is generated by this installer. Never prune current/helper-referenced releases
to satisfy a storage check.

## Validation and remaining QA

```powershell
python -B -m unittest discover -s docs/quests/master-yael/ops -p test_yael_release.py -v
```

Fault fixtures cover ordered backup→SQL→start, source evidence expiry, refused
production invocation, preflight/player refusal, SQL tampering, missing rehearsal,
and failures through stop/backup/lock/SQL/afterimage/start/verification/reopen.
They assert held state, at most one SQL application/start and no replay. CLI help
smokes pass. These tests do not replace an actual prepared image, LocalDev
installation or in-game QA. In-game public spawn, location, survival, corpse loot,
Sliver roll and absence from both managed and legacy instances remain separate
acceptance checks.

## First preparation held before mutation

Release-local-v1 preparation stopped at the spawn schema comparison before image
construction, selector changes, SQL or game lifecycle actions. The retained
Runtime.sql strips trailing whitespace from its output, removing the final empty
`Extra` field's tab in SHOW COLUMNS. The capture preserved that tab. A read-only
probe through the actual sealed Runtime.sql reproduced five fields for final
spawngroup column `wp_spawns`, versus the capture's six fields.

The corrected parser restores only a missing sixth field on the last row; it
still compares all types, nullability, keys, defaults and Extra values exactly,
and rejects malformed interior rows. Regression coverage includes the actual
stripped-output shape and changed schema values. The old sealed stage remains
immutable. Use the fresh release-local-v2/runtime-local-v2 paths after committing
and reviewing the correction. This failed preparation proves no test install.

## Second activation held before SQL

The release-local-v2 attempt passed preparation, closed and stopped LocalDev,
verified its full backup, and installed the locked boot configuration. It then
held before creating `spawn-sql-started.json` or selecting the candidate image.
The defect was a call to `assert_closed` at the SQL boundary: on LocalDev that
method requires a running world's IsLocked/GetPlayerCount RPC, so it cannot
serve as a stopped-process safety check.

The corrected SQL boundary requires `assert_stopped`, the exact persisted
locked-boot receipt and `ensure_locked_boot`, which verifies configuration via
the stopped volume. Running-world admission checks remain before stopping and
after startup. The fault fixture now models world RPC failure while stopped;
new tests reject missing, mismatched or unverified boot-lock evidence before
any SQL-attempt receipt. Ten tests pass. Neither sealed v2 nor its runtime was
modified by this source correction.

Do not replay v2 or run rollback SQL. Independently prove the current preimage,
baseline image/selector and untouched content, then use a separately reviewed
baseline-only recovery. Keep admission locked across baseline startup and
verification, restore boot configuration only after the running world is locked
and empty, and reopen only after preservation checks. Record the new runtime
generation and permitted market rotation. Fresh v3 sealing must use a new
capture authenticated against that recovery evidence; the old direct-heal
start timestamp must not simply be ignored. Commands above identify fresh v3
stage paths but are not an instruction to reuse stale v1 runtime evidence.

## V3 verified on test — December 7

Source 55e32b36 was sealed against v2 recovery-capture.json. An initial v3
invocation refused expired branch evidence before activation-started or maintenance.
After refreshing ancestry and checking current state, v3 completed its fresh
stopped backup, exactly three spawn rows, one candidate start and independent
twelve-worker verification. No uncertain activation was replayed.
Main and production were subsequently promoted and independently verified; see
[production evidence](../production-verified.json). Player encounter acceptance
remains open. This v3 record does not authorize replaying any activation.
