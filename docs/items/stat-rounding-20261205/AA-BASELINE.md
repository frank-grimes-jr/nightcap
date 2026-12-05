# December 5 AA baseline pairing

Production changed while the original rounding candidate was being prepared.
The previous production candidate failed its baseline preflight without mutation.
The new capture pins the reviewed THJ AA deployment image, world, zone,
shared-memory loader, both caches, changed quests, and signed client channel.
All remaining runtime files, binaries, publication entries and service identities
are freshly captured by the unchanged operator. LocalDev evidence remains on its
own baseline and must not be relabeled as this production build.

Provenance has separate meanings:

- `source` and `rounding_delta_source`: reviewed rounding implementation e49a47ba.
- `baseline_source`: deployed AA native source 32313f23.
- `baseline_evidence_source`: deployment evidence 7339d404.
- `capture_source`: committed versioned capture wrapper used for the observation.
- `packaging_source`: committed wrapper used to assemble the new offline package.

`capture_production_aa.py --packaging-source FULL_COMMIT` prepares and validates
support locally. Only its explicit `--capture` option stages the new archive
directory and runs public read-only queries. The fixed v3 paths cannot be reused.
Failed stages remain available for inspection. The four public AA catalog tables
must be InnoDB and are read in one read-only consistent snapshot. Complete row
fingerprints retain duplicates and NULL distinctions; full column/DDL hashes are
rechecked. Catalog hashes must match on both sides of item preimage capture.
The separate AA proof authenticates the exact baseline and preimage files.
No player AA ownership data is included in these public catalog proofs.

`package_production_aa.py` requires explicit new layout/build/native inputs and
fresh SQL generated from the v3 preimages. It preserves the reviewed bundled
operators and source projection, verifies capture source ancestry and unchanged
capture code, and adds the separate source provenance to the new manifest.
The existing package checks still require matching baseline zone, loader,
ItemData layout, validator, before/after native contracts and all public rows.
The added ring and AA spell-cache changes belong to the captured baseline, not
to rounding. This wrapper performs no preparation, activation, or publication.

The versioned package retains the original release CLI byte-for-byte as
`release_core.py`. Its thin `release.py` authenticates packaged files, then runs
that original CLI with `aa_preserving_runtime.Runtime`. This subclass overrides
initialization (proof authentication) and `snapshot` (original snapshot,
then public AA catalog equality, returning the original snapshot unchanged).
Thus pre-maintenance, closed-before-open and post-open snapshot boundaries
automatically enforce AA preservation through the original failure/hold paths.

The v7 adapter also delegates `world_start_evidence` to the authenticated
`native_world_probe.py`. The unchanged probe runs as the configured native
UID/GID 1000:1000 because container root lacks permission to inspect the native
process executable. Exact healthy container generation, image and user are
checked before and after; probe bytes and returned world hash remain pinned.
Market timing, epoch, price and offer guards are unchanged. The earlier v6
package is retained intact and must not be restaged as the corrected package.

For independent verification, the caller authenticates the final manifest and runs
`python3 aa_catalog_check.py --manifest-sha256 REVIEWED_DIGEST` at preflight,
after closed verification before opening, and after opening. The checker
authenticates every package file and exact capture association before querying
the four tables. Any failure blocks the corresponding deployment transition;
an after-opening failure requires a hold/investigation, never player rollback or
activation replay. These external gates supplement the original ownership,
saved-state, market, cache, config and runtime guards; they do not replace them.

Offline validation: seven capture/pin tests, four package-proof/checker tests,
and four snapshot/native-probe/closed-hold/unchanged-CLI dispatch tests.
Real MariaDB syntax, fresh capture, native build, full rehearsal, activation and
player QA remain separate evidence. No new gameplay or wiki-visible behavior is
introduced by these wrappers; retain the latest AA published/candidate labels
and report actual rounding deployment only after its verified receipts exist.
