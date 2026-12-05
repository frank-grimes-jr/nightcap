# Combined production operator — deployed and verified

The operator consumes the final policy and parent-generated full-row guarded SQL.
It is pinned to the Item Attunement production baseline cc1dfc09 / image675eb952;
only the zone binary and the five approved item-stat fields may change. Existing
AA ownership is hashed/preserved, never required to be empty. Client publication
is unchanged. Current compiled runtime-contract SQL is supplied by the native build.

`control.py capture --output PATH` reads production fingerprints only.
`control.py package --destination PRIVATE_STAGE --capture production-before.json
--binary PATH --build PATH --contract PATH --source REF` creates a local package.
It does not upload, preflight or activate. Parent owns staging and execution.

After staging/review, `release.py preflight` rehearses the final SQL forward,
idempotent forward, rollback and forward in a disposable MariaDB container using the pinned existing DB image,
then compares every cache record against the active cache. The five allowed
signed-int offsets are authenticated by `layout.json`; all other record bytes
must match. The clone has no player tables or NPC spawn table. It is on a private internal
network without published ports; only public allowlisted tables contain rows.
instance_list and discord_webhooks are schema-only. The unchanged loader uses
a SELECT-only fixture user; database/runtime errors in its log reject rehearsal
even if the process exits zero. Active MariaDB receives only read-only dumps.

`activate` requires zero players, closes gateway admission, drains, cleanly stops
the whole runtime, takes and verifies a fresh archive backup, applies guarded SQL,
boots the candidate, verifies saved-state expiry/one market rotation, full rows,
outside-item digest, rules, client/runtime files, unchanged services and twelve
stable mapped workers, then explicitly opens admission. Any uncertain transition
holds closed; do not replay an activation receipt.

`recover-rollback` is a distinct operation only for a confirmed clean stop before
any opening attempt. It takes a new stopped backup, reverses guarded item fields,
returns to the catalog-compatible Item Attunement image, and leaves admission
closed. It uses a separate helper evidence namespace. An opening attempt or a
partial unacknowledged config/backup action requires receipt/runtime reconciliation,
not replay or a player snapshot restore.

39 mocked lifecycle, content/cache and disposable-fixture tests pass. V1 failed
its conservative root-disk preflight gate before any rehearsal. Reviewed V2
places its temporary database, dump, cache and image context on /mnt/archive;
root retains a measured three-zone-copy/128MiB-overhead plus 1GiB reserve.
V2 preflight passed: 324798 cache records compared, 2614 approved changes and
322184 unchanged. Candidate image5c1edd63 and item cache539319ed are recorded in
preflight-status-v2.json. Active service identities were preserved and temporary
fixture containers/networks removed. Both only-task-owned package trees were
hash-verified and relocated to archive/retained with original-path symlinks;
see v1/v2-retention inventories/results. Read-only initialization and preflight
verification through the original v2 path pass. Root free1,635,729,408B was only
25,116,672B above the unchanged1.5GiB activation gate at final capture, so it must
be rechecked before activation. No unrelated cleanup occurred.
Production activation and post-open verification passed; see production-verified.json. Player encounter acceptance remains open. `production-before.json`
is a dated read-only capture, not a deployment result.
