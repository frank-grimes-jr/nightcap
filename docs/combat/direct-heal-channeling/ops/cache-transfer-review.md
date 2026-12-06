# Bounded content-cache acquisition review

The initial production export request was rejected automatically as a potentially
sensitive transfer. It was not retried. Subsequent read-only source inspection and
file-size inspection provide the following materially new classification evidence.

`server-mods/code/common/shareddb.cpp:931` builds the `items` cache as a
`FixedMemoryHashSet<ItemData>`. At line 975 it reads `ItemsRepository::All`,
zero-initializes each ItemData, copies item-definition properties (name, lore,
designer comment, stats, effects and other definition flags) and inserts the
definition by item ID at line 1266. There is no inventory, character, account or
ownership query in this cache-population method. The generated repository at
`E:/EQ_Local_Dev/akk-stack/code/common/repositories/base/base_items_repository.h`
lines 906–917 and 2494–2503 selects the `items` definition table only.

The `spells` population method in `shareddb.cpp:1679` selects
`spells_new ORDER BY id ASC` at line 1683 into spell-definition structures. It
does not read spellbooks, character spell memorization, player records, accounts,
credentials or saved state. These are game-content caches, including custom
content definitions and designer comments, not player-instance caches. Their
existing files are read only; no custom content definition is edited.

Read-only production `stat` returned:

| Source inside game container | Bytes | Expected SHA256 |
|---|---:|---|
| `/srv/nightcap/shared/items` | 436691360 | `968c5408d8d71da0799329f1c63980d91e2595297feb5d715809ceec2af1a844` |
| `/srv/nightcap/shared/spells` | 107714188 | `b3f795a4fd8ecd24af6c72a7f510c3c72520e00984a3c5cf66a70b04bb5a14c3` |

Requested destination is exclusively
`E:/EQ_Local_Dev/_worktrees/direct-heal-channeling-20261206/artifacts/direct-heal-channeling/ops/current-caches-v3/production/`
then the existing isolated build container `nightcap-qa-build-20261127` under
`/tmp/nightcap-direct-heal-current-caches-20261206-v1/production/`.
No external third-party destination, service restart, database query/write,
cache regeneration, player information or authentication material is requested.
Each copy must match its already captured current-runtime digest before use.
The purpose is target-matched offline healing measurements; the previous
historical fixture item cache cannot truthfully be labeled current.

Existing Windows correction artifacts and known builder fixture paths were
searched first. No exact current production item-cache copy was found. LocalDev's
different current pair has already been copied and verified successfully, allowing
local validation to proceed independently. This document requests narrower
re-review with new evidence; it is not itself permission to transfer.
