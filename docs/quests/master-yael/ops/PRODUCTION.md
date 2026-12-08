# Yael production promotion — December 7, 2026

The owner explicitly authorized main/server promotion. This new production-only
operator preserves the reviewed LocalDev operator and all existing sealed
stages. Preparation, activation and separate independent verification passed on December 7.
See [production evidence](../production-verified.json). Player acceptance remains
distinct from automated validation. Recorded activation commands must not be replayed.

`production_operator.py` authenticates every package file and retained helper
before import. It uses the current direct-heal production runtime's maintained
`production_release.runtime_class`, historical rounded-item guard, original-item
projection and AA checks. Those retained components are copied by the sealer and
hash-checked; old installer activation/recovery entrypoints are never invoked.

## Required proof pair

The package must include `--local-stage artifacts/master-yael/ops/release-local-v3`.
`production_gate.local_validation` embeds the actual raw receipts, not a summary
of test success: manifest, prepared/image, stopped backup, locked boot, SQL-attempt
and exact three-row afterimage, closed verification, opening, deployment and
independent verification, plus the local native proof, afterimage and SQL bytes.
Their hash links, source, image, twelve distinct workers and spawn SQL identities
must agree. A held/recovery-marked stage cannot qualify.

The production source may include new production tooling and documentation after
the tested local commit55e32b36. Its exact gameplay, migration/compiler dependencies,
lifecycle module and native-test source bindings must still match the local
release. Both environments must use the same reviewed SQL bytes and native patch;
the target-specific native binary must reproduce its own current production
baseline with143/144 inputs retained. A new gameplay, SQL or native-patch change
is rejected and must return to local validation.

## Sequence

1. Commit and promote the complete reviewed production tooling through dev/test
   and main. Capture current production through the read-only `capture.py`; it
   authenticates the current direct-heal receipt and exact running generation.
2. Run `package.py` with the current production predecessor copy/pin, current
   runtime capture, production native `build.json` and `candidate/zone`,
   `production-before.json`, `production-package-v2`, the actual production SQL
   rehearsal, placement/geometry and the required local stage. Use fresh stage
   and archive paths below `/mnt/archive/master-yael-20261207/` on the server.
   The sealer verifies the local/production pair **before** creating its output.
3. Review the sealed manifest and transfer only the authenticated package. Run
   `production_operator.py prepare` with its manifest SHA256. This creates a
   one-layer candidate image while leaving the live selector, SQL, gateway and
   runtime unchanged. It retains all native/cache/item/content/AA/client checks,
   exact spawn preimages, complete outside-table fingerprints and full storage
   reserves. The prepared receipt pins the local proof pair.
4. Immediately before activation, create fresh source ancestry with the retained
   `binary_release.ancestry(checkout, source, 'production')`; this verifies the
   observed remote main and test tips. Add `local_validation_sha256` equal to the
   sealed manifest's `files['local-validation.json']`, then pin the authorization
   file. The evidence expires after15minutes.
5. Invoke the sealed production operator with `activate`, manifest/prepared hashes
   and authorization file/hash. Then invoke `verify` separately with the same
   manifest/prepared pins. Keep all receipts immutable.

The operator's arguments match the local operator: `--stage`,
`--manifest-sha256`, `--prepared-sha256`, and for activation `--ancestry` plus
`--ancestry-sha256`. Running the local `release_operator.py` on production still
fails by design.

## Maintenance and failure boundary

Activation requires zero players, closes the gateway, retains its established
125-second drain and rechecks generation before a clean game stop. A verified
full stopped PEQ backup precedes any SQL or image selection. The stopped SQL
boundary checks stopped state and the exact saved gateway-closed boot evidence;
it does not query a stopped world. The reviewed forward SQL applies once, then
all three afterimages, protected content and outside-row hashes must pass before
candidate startup. Saved-state and market preservation, current caches and
native contracts remain mandatory through the closed startup and reopening.

Any failure holds admission/runtime safely and records a held receipt. There is
no automatic rollback, repeated SQL, repeated start or old player-data restore.
Never replay an uncertain activation. Retain current/helper-referenced images,
full backups and stages. Public wiki publication is separate from game deployment.

## Tests

`python -B -m unittest discover -s docs/quests/master-yael/ops -p test_production_yael.py -v`

Nine tests pass, including the real retained local-v3 receipt/native pairing,
raw receipt tampering, gameplay/SQL/patch drift, missing main/local evidence,
stale ancestry and player preflight refusal. Lifecycle fixtures exercise eleven
failure points through gateway close, stop, backup, boot lock, SQL, afterimage,
selection, startup, verification and reopening. They retain held-state/no-replay
behavior. The local boot-lock receipt binds to the original config hash; every
production receipt fsyncs its file and parent directory before lifecycle progress.
Tests reject a mismatched local lock and verify exclusive receipt creation with
file-before-directory synchronization. These are offline tests, not a claim of
production activation.
