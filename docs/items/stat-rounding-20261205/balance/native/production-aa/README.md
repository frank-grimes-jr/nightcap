# Production AA baseline successor

The concurrent December 5 AA release changed production to image
`b92fdb4f...`, zone `1e116cbb...`, world `7d064f34...`, and shared-memory loader
`255d3851...`. Earlier rounding production candidates are not valid successors
to that release. They remain unchanged historical artifacts.

This isolated build uses the actual retained AA source, Ninja compiler commands,
PCH, objects and libraries under `/tmp/thj-aa-completion-20261205`. It never
modifies that tree or its build outputs. The retained link and a fresh unchanged
`dungeon_service.cpp` compile must both reproduce the exact deployed zone.
The Ninja dependency graph identifies only that unit as a consumer of the two
rounded contract headers. The candidate overlays those approved headers and
retains every other native input, including all new AA/Item Attunement code,
world and shared-memory binaries. Signed client assets are outside this change.

All 569 before/after item contract cases and 15,776 negative mutations are rebuilt
and executed with current AA headers/compiler flags. The layout probe independently
confirms ItemData size 1332, ID offset 440 and all 24 typed offsets, bound to the
new loader hash. A new cache validator uses that same AA compilation environment.
Actual cache bytes, current SQL contracts and runtime preservation remain separate
paired release gates. Startup smoke refuses missing configuration before connecting
to any database. Finalization rechecks retained sources, PCH, objects and binaries.

The earlier 420 combat cases predate the AA deployment and remain historical
evidence. These native contract tests do not reclassify them as current-AA combat
validation. Supplementary current-AA combat work has its own artifacts.

Only the applied rounding policy and contract-header delta are shared with the
already validated LocalDev release. Its literal baseline/build receipt remains
unchanged; a reviewed source-equivalence binding must not relabel that history.

Build complete: retained link and unchanged-unit recompilation both reproduced
`1e116cbbc9bde7ac1ba580d737704d078cd6e89b130f9fbff479e1fcd026feef` exactly.
The candidate is `332483e245b6b9cb2ffab9abc20be022a5f761ba582e9516babf96e4c869cd8c`,
retaining 143 other link inputs and the exact AA world/loader binaries. All native
guard tests, fresh layout proof, startup smoke and post-build source/PCH/input
immutability checks passed. `build.json` summarizes the full artifact receipt.
No database, service or client mutation was performed by this build task.

Receipt `binaries` lists only the zone delta required by the paired release
manifest; unchanged world and loader hashes live in `preserved_binaries` and
`baseline`. The metadata-only schema correction retains original receipts and
the exact executed builder source. Layout provenance exposes `paired_zone_sha256`
for the package contract. No executable was rebuilt for these schema corrections.
