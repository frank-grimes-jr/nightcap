# Strict native reward contract pairing

The first LocalDev rehearsal exposed a real binary dependency: rounded custom
items no longer matched compiled `NightcapDungeon::ContentChecks` and
`CacheMatches`, so `CatalogReady()` refused dungeon entry. Last Lantern also
uses compiled armor expectations through `last_lantern.inc::Cached()`. A passing
database/cache rewrite alone does not establish a usable gameplay release.

The correction regenerates exact authored expectations through the same approved
24-field rounding policy. It does not weaken the guards, accept both versions,
learn acceptance hashes from a live database, alter schema checks or change
non-stat item fields. Exactly 58 item SQL checks change; the other 613 content
checks and all 51 schema checks remain identical. Of 569 generated cache cases,
516 have rounded expected values. Both headers are consumed by
`zone/dungeon_service.cpp`; the scoped candidate recompiles that unit only.

`item_stat_contracts.py` projects sparse authored rows without adding absent
fields. `dungeon_refresh_contract.py` rounds after the previously reviewed reward
corrections and updates every authored SQL occurrence, including repeated rewards
in the Chapterhouse contract. `last_lantern_content.native_catalog()` rounds its
native guard expectations while retaining the historical authored catalog and
installation SQL. Fresh installation must run the final rounding pass after all
authored generators; existing environments need paired guarded data and binary
activation. `lantern-before.json` and `lantern-after.json` are full authored
catalogs differing only in approved item fields, for explicit operator checks.

`prepare_native.py` emits an actual `EQ::ItemData` regression fixture: all 569
before/after items, 516 changed-afterimage rejections by the old guards, and
15,776 negative mutations of guarded stats and protected properties. Assertions
are enabled explicitly. The generated large C++ fixture is reproducible output;
the generator is the maintained source.

`build.py` verifies every retained link input, recompiles the unchanged unit and
requires byte-identical baseline reproduction independently for production and
LocalDev. It then compiles the generated headers, exercises both guard versions,
and relinks a candidate retaining 143 native inputs, including each environment's
existing Item Attunement implementation. No runtime installation occurs here.

The separately compiled `cache_validator` consumes one actual shared/items path,
checks the file bounds and typed ItemData layout, resolves all 441 dungeon and
128 Lantern IDs, and runs the actual strict `CacheMatches` methods. It also checks
the extra standard dungeon item flags enforced by CatalogReady. Success emits
JSON with `status: PASS`, `dungeon: 441`, `lantern: 128`, and `item_size: 1332`.
Use it with the exact candidate cache, alongside all SQL/schema and full Lantern
content checks. Build success does not replace that environment gate or player QA.

Ten relevant Python projection/current-contract/readiness tests and deterministic
regeneration checks passed. An additional unchanged schema-collation integration
test could not access Docker under the sandbox; it is not counted as passed.
The paired operator independently executes all 51 actual schema checks.
