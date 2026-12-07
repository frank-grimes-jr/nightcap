# Master Yael native and geometry evidence

The final change is a three-line addition to `NightcapDungeon::SelectSpawn` in `zone/dungeon_service.cpp`. NPC 39138 is rejected in zone 39 whenever the instance ID is nonzero, before the unmanaged-run early return. Public instance 0 retains the existing behavior; legacy and managed instances cannot inherit the restored public spawn. The final change does not modify `dungeon_catalog.h`, reward contracts, class layout, rules or serialized state.

## Native build scope

`build.py` authenticates the current direct-heal release's complete 144-input link map and retained source/header receipts, then freshly relinks each baseline exactly. It compiles only the retained `dungeon_service.cpp` with the scoped patch, replaces that object and retains the other 143 inputs unchanged. Current target-specific direct-heal protection, stat corrections and earlier custom content remain in those authenticated inputs, including the retained production Twin Grip implementation. This is a reproducible incremental build, not a full-source rebuild claim.

| Target | Required current baseline zone SHA256 |
| --- | --- |
| LocalDev | `1e89d3bf91b2c2c686eca503a82d401cca69c9573d7678241a771c2822ff0f83` |
| Production | `0d41b6bff045f006bc3935989254912fdd2754367c8c12a165ebc4b71f3773c7` |

Both final v2 builds passed. LocalDev successor is `14b7b744ba4772488215f97179a1130c45e105b75e9e5769c1022e730a09fbfc`; production successor is `ceac213ea820eaab2f98a9cbb5e286dc0f2da631e82ed53a48b739b9fb880c8f`. The shared scoped patch hash is `610daabad9e802fbb36a3bf919456617bc1b3d2771a56dc84619214c3715e139`.

The compiler uses the retained target-specific VFS headers and ordinary copied preamble, avoiding historical stale-PCH assumptions. Each target needs one consumer compile plus baseline and successor links, strip proof, dependency check and a missing-config smoke that exits before database access. No world/shared-memory/client rebuild or item/spell-cache regeneration is required. Other binaries remain unchanged. Full receipts and binaries are under `artifacts/master-yael/native/v2/{local,production}/`; compact `*-build.json` receipts are the authority for passed status.

The superseded v1 header-only design stopped at a strict patch-preimage mismatch before compilation and remains retained in the isolated builder. It is not an installation candidate. The final v2 design is stricter: a catalog exclusion alone would have left unmanaged legacy instances eligible.

The original header dependency audit found `dungeon_catalog.h` directly in `dungeon_service.cpp` and transitively through `dungeon_policy.h`/`dungeon_service.h` in combat, client, loot, spawn, tasks, scripting, zone and shared-DB units. Only `SelectSpawn` reads `ExcludedNPCs`, but the final source-only guard avoids changing that header altogether. The retained input symbol scan found no emitted `ExcludedNPCs` symbol (the compiler optimized the table lookup). This audit is not a reason to rebuild unrelated consumers.

Existing dungeon content checks pin specific objective/spawn rows; the reviewed contract contains no Yael/Guardian row and no unconditional whole-table spawn/NPC count. The restoration still requires its own guarded SQL preimages and a full contract validation after applying that SQL to the isolated fixture. Native build success does not establish SQL correctness or deployed visibility.

## Geometry and navigation

`geometry.py` copies the current public Hole map/nav definitions read-only and builds isolated probes using the retained server map loader/raycaster and native navmesh `FindRoute` implementation. Production hashes were independently read and match LocalDev:

- `hole.map`: `0ef90649ca040a99aa2bee06864a68e9e3e65d41a081e903723ec0d935252e93`
- `hole.nav`: `7d646ad734f05d86bb7ae829c6255d7f7e4ed4470770456ac7770e09e3fde399`

At historically sourced world X 210, Y 733, the native center floor is Z **-899.236389**. The five center/±4-unit samples range from -900.477 to -897.995, each with at least 80 units of unobstructed headroom. Historical spawn Z -892.9 is 6.336 units above that center floor; collision-floor Z and an NPC's spawn-center Z are not interchangeable.

Four native route legs between that point and the two nearby stock approach locations complete in both directions, without partial/stuck/teleport results. Both torso-height approach rays are clear. The Guardian's location has floor Z -895.656 and its own spawn Z -876.88, so its vertical placement should not be copied onto Yael. The Brewall label's XY has a different floor and its label Z is not placement evidence.

The final approved spawn XYZ `(210,733,-892.9)` was also checked separately at its exact stored FLOAT Z `-892.9000244140625`: four bidirectional routes complete and both approach rays are clear (`final-spawn-geometry.json`). Heading 256 is an authored facing choice recorded in the placement decision, not a recovered historical heading or a navmesh result.

Full ground samples, routes, source hashes and line-of-sight checks are in `geometry.json`. These establish static map connectivity and clearance, not client appearance, NPC-size-specific settling, heading correctness, pulling behavior or encounter balance. Owner in-game placement/loot acceptance remains separate.

No runtime service, live database, saved state, client or production image was changed by this native work. Installation and publication require their separate release gates.
