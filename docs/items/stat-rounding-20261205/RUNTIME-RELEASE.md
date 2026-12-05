# Rounded equipment runtime and evidence

Use `release-status.json` and the environment-specific verified receipts for
deployment state. This guide records this release's procedure, not standing
permission for another maintenance window. `ops/PAIRED-RELEASE.md` is the retained
original operator specification; its old production baseline is superseded by
`AA-BASELINE.md` and the v7 provenance.

LocalDev uses immutable package `release-local-v3`. Its original SQL succeeded;
the selector hold and later process-probe hold are retained. The reviewed
`continue_local_v3_v2.py` completed one fresh boot without replaying SQL, changing
the selected image, or restoring player snapshots. Its terminal resolves both
historical holds. `verify_local_v3_continued_v2.py` produced `local-verified.json`
after independent verification. Neither continuation may be replayed.

Production uses `release-production-v7`, manifest
`8fc3ca8c6cdd9959ec25354d7a6e0a04b6f607e9ae14008b554912baead16b29`.
It preserves the deployed AA world, loader, catalog and signed client while
replacing only the zone's compiled reward guards and approved item stat fields.
The original release core remains byte-identical. The added runtime checks AA
catalog equality at every snapshot and probes the native world as authenticated
UID 1000:1000. LocalDev and production must use the same tested probe hash.

The interrupted package upload was completed using verified prefixes and an
archive-only binary delta; the final zone is byte-identical to the tested native
build. See `transport-v7.md`. The first preparation built the candidate image,
then stopped at the storage gate before creating a fixture. Verified archive
retention preserved inactive releases and their canonical paths. No Docker image
pruning, active release deletion or storage-gate reduction was used.

`prepare_retry_v7_remote.py` authenticates the original failed attempt and reuses
only that exact image after checking all binaries, ancestry, dependencies and
supervisor validation. It holds the original deployment/GM locks and calls the
unchanged full preparation: fresh baseline and outside-row fingerprints, public
fixture import with FLOAT preservation, forward/replay/rollback/forward, typed
cache, compiled consumers and final preservation/storage checks. It does not
synthesize a prepared receipt from the earlier failed attempt.

Read status with `prepare_retry_status_v7.py`, not the earlier v7 status helper.
The collector authenticates nine retained proof files and saves them locally.
`verify_prepare_retry_v7.py` binds the successful terminal to the actual prepared
file and reviewed helper/source. `activate_production_v7.py start` requires that
resolution, verified LocalDev, source ancestry on main, fresh zero-player checks
and unchanged live state. It creates a one-shot intent. Use `status` afterward;
never repeat `start`. For this deployed rounded state use
`collect_production_v7_v2.py` for independent verification, including AA preservation
and the preparation resolution. The original `collect` creates a fresh historical
operator whose augment audit expects unrounded stats; retain that diagnostic rather
than modifying the immutable package or historical release.

The separate `verify_rounded_production_v1.py` authenticates the original historical
source and projects only its approved stat expectations from pinned before-images.
It executes all original 232 full-item and 56 configuration predicates, then the
unchanged current full-row, cache, schema/content, native runtime and AA checks.
It performs no lifecycle action or SQL mutation. The collector archives its exact
committed source separately and records its source/hash and verification proof.

`finalize_evidence.py` writes deployment claims only after all runtime proofs and
the 36 current-AA native cases plus four controlled Mana Blaze landings match
their exact archived inputs/outputs. The older 420 cases retain their pre-AA
scope. Player acceptance is separate; use the explicit Palwar, inventory,
augment, effect and encounter checks in `README.md`.

After verified production, `wiki_update.py --deployed` updates repository
projections. `prepare_public_wiki.py --prepare <fresh directory>` builds a separate
candidate from the exact retained public/AA source, preserving its existing
language and unrelated pages. Neither command publishes. Retain the historical
source-review backlog and record public publication as pending until authorized
and independently verified.
