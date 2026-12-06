# Production correction operator

Use a fresh immutable stage below `/mnt/archive/item-stat-rounding-scope-20261206/`.
The archive must be a distinct mounted filesystem and its configured directory
must already exist. Retain all earlier packages. No old activation is replayed.

`package_production.py` is offline. Its spec uses the LocalDev package input
names plus `original-preimages.json.gz`, the authenticated production pre-rounding
capture (SHA-256 `94d0efdaa10865611d27d0031866934de640eb233ff139a104b29593eeb5d347`).
The prior stage is retained production v7, manifest
`8fc3ca8c6cdd9959ec25354d7a6e0a04b6f607e9ae14008b554912baead16b29`.
Only explicitly named, authenticated runtime/support helpers are reused. The
new SQL, policy, native candidate and metadata must be freshly reviewed and match
the current production capture. The source parameter binds committed operator
bytes. A release launcher must prove that source is on current main before
activation; packaging alone is not branch approval.

```
python -B package_production.py --spec reviewed-spec.json --destination fresh-local-stage
python3 -B STAGE/production_release.py prepare --stage STAGE --manifest-sha256 HASH
python3 -B STAGE/production_release.py activate --stage STAGE --manifest-sha256 HASH --prepared-sha256 PREPARED_HASH
python3 -B STAGE/production_release.py verify --stage STAGE --manifest-sha256 HASH --prepared-sha256 PREPARED_HASH
```

Authenticate transferred bytes before running any staged code. Use a one-shot
remote job with retained output/exit status; never resubmit activation after an
ambiguous connection result. Preparation refuses live SQL, selection, lifecycle
or admission actions. Its isolated fixture performs forward/replay/inverse/forward,
full-row and typed-cache comparisons, unchanged schema/content checks and compiled
Dungeon/Lantern guards. The current generation, native binaries, signed release,
client publication, unrelated services and all four AA catalogs remain pinned.

The historical augment initializer is executed with its original 232 full-item
and 56 configuration predicates. Only its stat expectations are projected from
authenticated originals through the former broad policy and the explicit new
correction. Preparation/activation use the exact before state; independent
verification uses the exact after state. No checks are skipped or converted to
success. An original-to-before mismatch refuses the adapter.

Activation uses the independently tested LocalDev lifecycle core with the retained
production adapters: zero players, closed gateway and 125-second drain, clean
whole-runtime stop, verified fresh backup, current player/state/market preservation,
guarded SQL, paired image/cache startup, twelve stable workers, market rotation,
config preservation, reopen and final verification. Production uses the gateway,
not LocalDev's Compose selector or temporary locked configuration. World process
identity uses the same authenticated UID 1000 probe as verified LocalDev.

The explicit production stopped-state guard additionally checks current native
files through a read-only mount, unchanged cache/runtime/config, AA catalogs,
publication and unrelated services. Storage thresholds are unchanged from the
retained paired runtime. No pruning or reduced limits are supported here.

On failure the tested core holds admission. There is no automatic recovery,
inverse, player snapshot restoration, or activation replay. A failed pre-open
release requires a separately reviewed recovery. Once opening is attempted, never
rewind the current player's progress. The independent verified receipt binds the
manifest, prepared receipt, deployed receipt, exact image/generation and historical
guard proof. Deployment does not establish owner gameplay acceptance or public
wiki publication.

## Compact production package and retained rehearsal data

The first production package refused the unchanged storage gate before creating
an image, fixture or preparation-started marker. Its stage and failure log remain
immutable. The second package uses `objcopy --strip-debug` on the proven native
candidate: 53,549,840 bytes instead of 322,899,944. `stripped_proof.py` binds the
original native/operator/layout receipts and exact strip source. All allocated
sections, executable bytes, program headers and dynamic symbols remain; only
debug sections and section-table header metadata change. No storage limit is reduced.

`archive_fixture.py` provides separately invoked inspect/compress/retire/restore
operations for exactly three closed public-only historical fixture databases.
It verifies real disk restoration, logical hashes, ownership, permissions,
extended attributes and nanosecond modification times before removing duplicate
uncompressed bytes. Deployment/GM locks, mount/process checks and public/schema-only
provenance protect live and player data. Dumps, caches, logs, backups and original
release receipts remain. Restore reconstructs the original database directories
from the retained tar and metadata manifest. Never replay a partially completed
operation; inspect its retained intent and receipts first.
