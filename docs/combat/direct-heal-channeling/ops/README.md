# Direct-heal binary release operations

Status: prepared operators and read-only baseline evidence only. No deployment,
image build, transfer, admission change, SQL write, or cache rebuild was performed
by this preparation. Root release coordination must authorize each concrete stage.

`capture.py` authenticated both current correction releases and checked their
corrected **after** content contracts, item definitions, AA catalogs, native
workers, runtime files, item/spell caches, rules, signed client publication and
service generation. Fresh captures are in `artifacts/direct-heal-channeling/ops/`.
Production had one player; LocalDev had zero when captured. These are observations,
not maintenance authorization or a future player-count assertion.

## Review and invocation boundaries

1. Commit reviewed gameplay, native build/measurement evidence and these operators.
   `package.py` requires the operators and gameplay/test source to equal that
   commit. It validates the native candidate receipt against the environment,
   current zone baseline, exact zone digest, canonical spell catalog and the
   committed feature patch from audit baseline `8d63e14`. It packages no SQL
   migration, rollback SQL, cache validator or old activation receipts.
2. Use a new versioned destination and fresh current capture. Seal with explicit
   predecessor manifest pin, native receipt, source and archive paths. Review the
   manifest and native **measurement** evidence before permitting preparation.
   Candidate build success alone does not establish gameplay acceptance.
3. After root authorization, transfer/authenticate the immutable package and run
   `release_operator.py prepare`. This builds one zone-only image layer from the exact
   current image, checks all five native binaries, dependencies and supervisor,
   and saves a new immutable preparation receipt. It does not change the service.
4. Immediately before activation, call `binary_release.ancestry(checkout, source,
   environment)` with fetched refs; it verifies live origin tips and ancestry.
   LocalDev requires source on test. Production requires source on test and main,
   plus `local_validation` from `binary_release.local_validation(local_stage)`,
   which carries the actual LocalDev manifest, prepared, image-built, activation,
   closed verification, opening, deployment and independent receipt chain. The
   production operator verifies all hashes, source binding and 12 worker hashes.
   An ancestry receipt expires after 15 minutes. Bind the authorization file
   and prepared receipt by their SHA256 arguments to `release_operator.py activate`.
   The root coordinator must inspect those receipts, not invent their fields.
5. The operator refuses any existing activation/opening/held/deployment receipt.
   With lifecycle locks held it checks zero players, closes admission and drains,
   checks the same runtime generation, stops cleanly, backs up the full stopped
   database, retains current saved state and checks all preservation contracts.
   It selects only the candidate image and starts once with admission closed.
6. Verify 12 matching zone workers, unchanged world/ucs/login/shared_memory,
   unchanged caches/content/AA/rules/client/runtime/services, the expected current
   saved-state transition and one market rotation anchored to native world start.
   Restore LocalDev's stopped boot config, open admission, verify again, then run
   `release_operator.py verify` independently with exact prepared and manifest pins.

Every failure holds for inspection. No automatic rollback, player-state restore,
activation replay, migration or cache regeneration exists in the new flow. A
failure after any opening attempt never automatically stops active players.
Retained helpers are authenticated dependencies; their old migration entrypoints
are never invoked. Local selector changes use the exact game-service block and
preserve the other Compose image pointers.

## Storage policy

This is the existing binary-only policy, not a SQL migration. The root minimum is
1,200 MiB plus three measured zone sizes and 128 MiB image overhead; archive needs
the measured full PEQ data/index size plus 512 MiB and two zone sizes. Shared
volumes require the sum, not the larger individual reserve. Production archive
must remain a separate mounted filesystem. The operator never prunes images,
archives or backups. A SQL clone, regenerated item/spell cache or migration undo
reserve is not applicable because none is produced by this release. Checks run
before/after image construction and before/after full stopped backup.

## Validation

`python -B -m unittest discover -s docs/combat/direct-heal-channeling/ops -p test_binary_release.py -v`

Fourteen tests cover successful ordering/no SQL, refusal of replay, preflight player
gating, seven lifecycle failure points with hold/no repeated startup, production
promotion requirements, current remote ancestry, actual LocalDev receipt chains
(including Windows newlines and tamper rejection), additive disk boundaries and
forbidden migration methods.
They also cover common prepared-receipt mismatch rejection, LocalDev envelope
helper selection, and missing/mismatched native measurement/cache/result gates.
The real authenticated LocalDev and production helper sets are copied into isolated
temporary stages and instantiate the corrected policy without runtime IO. The
regression also demonstrates rejection when its required projection is missing.
Direct `--help` CLI smoke passes for capture, cache capture, package and release
operator entrypoints. The operator is named `release_operator.py` to avoid
shadowing Python's standard-library `operator` module.
These tests do not replace package authentication, native measurements, actual
prepared-image checks, independent post-activation verification or in-game QA.

## Concrete package inputs

Run from `E:/EQ_Local_Dev/_worktrees/direct-heal-channeling-20261206` after the
final reviewed operator/native source commit and both required native measurements.
Replace `SOURCE_COMMIT` with that actual 40-character commit; do not use an earlier
gameplay-only commit. These are offline sealing commands, not authorization to
prepare images or activate services.

```powershell
python -B docs/combat/direct-heal-channeling/ops/package.py --previous E:/EQ_Local_Dev/_worktrees/item-stat-rounding-scope-20261206/artifacts/item-stat-rounding-scope-20261206/install-local-v1 --predecessor-pin c1da0b5588149331f3cc36de8a70b8a964902669176d274cbdc29881cc9cd9d6 --capture artifacts/direct-heal-channeling/ops/local-before-v1.json --zone artifacts/direct-heal-channeling/native/v2/local/candidate/zone --native-receipt artifacts/direct-heal-channeling/native/v2/local/candidate.json --source SOURCE_COMMIT --archive E:/EQ_Local_Dev/_worktrees/direct-heal-channeling-20261206/artifacts/direct-heal-channeling/ops/runtime-local-v1 --output artifacts/direct-heal-channeling/ops/release-local-v1

python -B docs/combat/direct-heal-channeling/ops/package.py --previous E:/EQ_Local_Dev/_worktrees/item-stat-rounding-scope-20261206/artifacts/item-stat-rounding-scope-20261206/release-production-v2 --predecessor-pin 6ab2e7fbd61759723b92ad9802e902baaca800a3ddf0a763508b8fdb51ef934a --capture artifacts/direct-heal-channeling/ops/production-before-v1.json --zone artifacts/direct-heal-channeling/native/v2/production/candidate/zone --native-receipt artifacts/direct-heal-channeling/native/v2/production/candidate.json --source SOURCE_COMMIT --archive /mnt/archive/direct-heal-channeling-20261206/runtime-production-v1 --output artifacts/direct-heal-channeling/ops/release-production-v1
```

Archive directories must exist before `prepare`; only create those fresh scoped
paths after release coordination approves preparation. Any drift from the captured
service generation, workers, content, caches, client or AA catalog requires a
fresh reviewed capture/package version, never editing an immutable old receipt.

The first LocalDev preparation stopped before runtime initialization because the
package omitted the authenticated `projection.json` policy dependency. No image
or service changed. The dependency is now included, and a regression constructs
the actual policy from both environments' authenticated helper sets. Retain v1
as failed evidence; use a fresh v2 package and archive after the corrected commit.
