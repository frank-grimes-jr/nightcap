# Production v7 staging recovery

This is archive transport evidence, not gameplay deployment or player acceptance.
The original 300-second upload timed out partway through `rollback.sql.gz`.
Read-only inspection at 2026-12-05T18:05:16Z found 32 complete files, one partial
file (5,505,024 bytes), eight missing files, no extra stage files, and no loaded
prepare unit. The manifest already matched
`8fc3ca8c6cdd9959ec25354d7a6e0a04b6f607e9ae14008b554912baead16b29`.

`resume_stage_v7.py` verifies exact source prefixes, appends only missing bytes
under an exclusive file lock, and verifies final hashes in a batched inventory.
It excludes `zone`. Existing bytes and immutable package files are not replaced.
Six offline tests in `test_resume_stage_v7.py` passed. These execute prefix
checks and inspect generated receiver guards; they are not remote integration tests.

The zone differs in size: baseline 322,681,864 bytes; candidate 322,677,888 bytes.
An xdelta3 delta of 8,382,538 bytes reconstructed the exact candidate in the
isolated compiler container:

| Artifact | SHA-256 |
|---|---|
| Baseline zone | `1e116cbbc9bde7ac1ba580d737704d078cd6e89b130f9fbff479e1fcd026feef` |
| Candidate/reconstructed zone | `332483e245b6b9cb2ffab9abc20be022a5f761ba582e9516babf96e4c869cd8c` |
| Delta | `673f954ff9bd3cc810ecd8b29fdf87001854ffb979af100d1056754813277f11` |
| xdelta3 executable | `326f51f66d401306b69c9273a04b84a1bbac1089986fdff8ed412ce2de750cd0` |
| Debian package | `90e8e79355e94ba203797e36a467b02e2454bc7c7670e1b9da142e0b3166fe4f` |

The utility is Debian bookworm amd64 `xdelta3 3.0.11-dfsg-1.2`. The package was
downloaded over HTTPS from the configured Debian repository and matched the
SHA-256 in retained APT metadata. It was extracted in an isolated temporary
directory; no host package installation or live-image changes were performed.
Dynamic dependencies are libc, libm and liblzma, supplied by the isolated image.
Raw delta, executable, package and operational captures remain local artifacts.

`apply_zone_delta_v7.py` uses a fresh network-disabled, read-only container of
the exact AA baseline image, mounts only archive support/output, authenticates
the baseline and reconstructed zone, and links the result exclusively into the
missing stage path. `test_zone_delta_v7.py` passed five tests inside the Linux
builder using real temporary files and mocked Docker/systemd calls: successful
exclusive placement, corrupt payload refusal, corrupt reconstruction refusal,
existing-zone preservation, and loaded-prepare-unit refusal. No test starts a
prepare job. Local exact reconstruction separately tests the real xdelta utility.

`start_prepared_v7.py` is a separate one-shot action. It authenticates the complete
manifest/file inventory and both transport receipts, requires no existing unit
or request, writes an exclusive request and starts only isolated preparation.
Successful transport or image construction does not waive storage, rehearsal,
activation or post-open verification gates. Runtime outcome is recorded in the
separate release evidence; this document does not assert preparation/deployment.
