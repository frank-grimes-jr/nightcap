# Personal-era native LocalDev successor

## Appearance-preserving successors · December 9

`compose_local_20261209.py` reproduces both the reviewed progression parent and
the newly deployed appearance parent, then combines their disjoint object
changes. The resulting LocalDev zone is
`cbb5f75c5918ee9473a9f58f80cc560a8a84b0f93c23add070269ff581831dcb`.
The current appearance baseline has 144 inputs; the successor preserves 136,
replaces the same eight progression consumers and adds the progression module.
The appearance `dungeon_service.o` is retained exactly. Independent composition
review and both raw parent receipts are pinned in
`artifacts/personal-progression/native/successor-20261209/local/build-reviewed.json`.
The first isolated composition attempt stopped at a proof-helper namespace
error; a fresh `local-v2` stage passed both parent reproductions, strip proof,
dependency checks and the missing-config startup check.

Production uses its own eight source units and native objects, with no import of
LocalDev's older AA implementation. `production_build_20261209.py` starts from
the current appearance baseline. The inherited VFS alone did not identify the
shipping AA and packet source: their actual Twin Grip v2/v3 compile receipts
identify the retained files. Those exact files are patched and archived.
Independent review replayed all eight patches and matched their additions and
deletions to the reviewed feature. Diagnostic `__FILE__` path constants account
for the AA/packet relocation differences; the code bytes and all other
relocations match.

`finalize_production_20261209.py` retains the original attack compile flags,
including `-g`: the unchanged attack then matches all 239 functions. Omitting
that flag changed optimizer output in two functions, so the initial candidate
is not the final authority. The final production zone is
`df9ec74f49be431fd5b26df7cdb1e301463de23aaa0f797e0c4dce416e75ea1f`.
`production_evidence_20261209.py` compares 443 initialized logical identities
with zero decoding errors, including shared rule/opcode/dialogue state, before
configuration or database access. Debug symbols require `break *main` to stop
at the exact entry address; the PC assertion remains mandatory. Packet/effects
normal-flow call multisets match, and the changed cleanup calls lie outside
the conservative normal-flow graph. This remains bounded preservation evidence,
not exhaustive unwind or out-of-memory testing.

The production artifacts are under
`artifacts/personal-progression/native/successor-20261209/production-final`.
Final `build-reviewed.json` is pinned by SHA256
`f4852f36ea66c9ceb505868f7d534a6445a9f0e024d6042b27950a01b38ee10a`.
It binds independent transplant review
`e75b2bf7473a49dcecef7b4aeb98d4520bbc81b64f28da1f3e2319699d1e00ec`
and preimage review
`61f06cca89d8f8eebad542e0c65cf79d2c987c95d3d14c44af30e171b5730ed1`.
All 52 supporting raw-file hashes were verified again after receipt binding.
These build records do not establish deployment or player acceptance; use the
separate release and independent runtime receipts for those claims. All builds
ran in the network-isolated build container, with no game runtime installation
or database operation by these scripts.

`local_build.py` binds gameplay source `46b8d2ebfd601ba615e4c139fc7c96a1de43960d` against base `548d79f06e93cdf0a09b47c6b5310013d9e7e4f3`. It starts with the retained Yael LocalDev zone `14b7b744ba4772488215f97179a1130c45e105b75e9e5769c1022e730a09fbfc`, reproduces its original 144-input link exactly, and transplants only reviewed changes onto each real shipping source. It replaces eight consumer objects and adds one module: 136 retained inputs, 145 total. It does not install a binary or alter services or data.

The eight consumers are aa, attack, client_packet, client_process, effects, exp, task_client_state and zoning. Zoning was absent from selected overrides; its retained original bytes are recorded separately. Include placement and the AA hunk require explicit target adaptation; the other body patches apply without fuzz. Archived before/after source and actual patches permit offline reconstruction. Repo delta digests separately bind the approved committed changes.

LocalDev retains an older 1,845-rank compiled AA policy (`e0b52b7c3cecd43ec4c17a0af0c9b9124675c0949c8894ca641e75b6b3d80273`) and an existence-only RequiredLevel check. All 1,845 IDs belong to the new 2,112-rank progression manifest. This release preserves that original LocalDev whitelist and condition; it does not import the newer production AA implementation as an unrelated change. Production needs its own native build and evidence.

The original PCH fails validation against current retained headers. Builds use its ordinary preamble through the target's retained VFS, without bypassing PCH checks or changing Client/Mob layouts. All eight unchanged source units were first rebuilt with the same flags used for their successors. All 684 same-named gameplay entrypoints match shipping code plus normalized relocations. Compiler-generated helper comparisons account for actual constant payloads, four-way switch destinations and local lambda RTTI ordinal renumbering. Global constructors have compiler-generated cleanup differences and must not be described as exact source-object reproductions. Independent review classified packet/effects differences as exception-only; their normal-reachable call counts match. GDB snapshots at an asserted main-entry breakpoint compare all 441 initialized identities, including RuleManager, opcode registry, dialogue strings and guards: all logical hashes match with zero decode errors. A bounded 13-case allocation-failure probe also matched outcomes and normal destruction, with 127,689 allocations in both binaries; this is not exhaustive OOM verification. A zone linked from all eight fresh unchanged objects passed its missing-config startup before connecting to a database.

Evidence is under `artifacts/personal-progression/native/`: `preimages-v1/`, `local-aa-policy-audit.json`, the extracted policy fixtures, and `local-v1/` for the successor. Final packaging requires both root-pinned transplant and preimage reviews, in addition to binary, source and input proofs. A successful compile alone is insufficient.

Tests include actual extracted cache, permit, eligibility, task-shape, final-hail, private-proof and committed-kill functions compiled with injected fixtures (`tools/tests/test_personal_progression_native.py --emit DIR`). Separate tests cover task persistence and real isolated MariaDB proof semantics. These do not replace owner in-game QA for zoning, shared/private kills, final completion, disconnect/relog, and client spell/AA presentation.

Built LocalDev candidate: `83c4e27c8ca71ece42a96cd589e4c1a5183fb196edd08445c6442fc57cde1797`. The current-source extracted native fixture is bound in `validation-current.json`; historical fixture receipts remain separate. This document records build evidence only, not installation or player acceptance.

Final independent preimage review is `PASS_BY_REVIEW`, pinned by `local-v1/build-reviewed.json` (SHA256 `8419748d354f41081eea3f21cf4e137afc2e865cd82abdbe7cf1ab95883a5a91`). The original pending `build.json` is retained unchanged. The reviewed receipt binds preimage review `0add88562f3b6d897d206a04dedbab030312bfe7c8181f269ca9aaa57d57a697` and staged transplant review `199c685a08fc2298aab0f0891d0808d16c0a39c6bb4ecbb5c0c1a57e13a5302e`. All 46 supporting evidence hashes were checked before binding. `validation-current.json` records the fixture run before review completion; its historical pending-review label is not a later deployment claim.
