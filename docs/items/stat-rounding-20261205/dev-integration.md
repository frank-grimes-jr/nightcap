# Dev prerequisite integration — December 5, 2026

The integration branch retains the four completed rounding commits at backup
`backup/item-stat-rounding-dev-pre-main-20261205` (`4f6f991eb`) before aborting
its original cherry-pick sequence. Merge `58ddbd59e` brings pinned production
main `1884c7694` into dev by three-way merge; native correction `0e8bca09e`
and harness `06a72c33` are integrated as `d68c2d170` and `cd939aebf`.

Production main supplies the previously missing Last Lantern and current dungeon
prerequisites. Resolutions preserve the rounding bootstrap, migration tools,
capacity implementation/previews and scoped historical dev receipts. Verified
production release evidence replaces superseded candidate descriptions. Five
obsolete Hate B preview articles are superseded by the same live generated slugs.
Automatic merging duplicated AA install/activation blocks and their fixture;
these are removed, leaving AA source and fixture equal to pinned production.

The resulting native source differs from pinned production only in the two
rounded generated guard headers. Native build and paired runtime rehearsal
receipts refer to retained production/LocalDev binaries plus the guard correction;
they do not certify deployment of an entire historical dev tree. No runtime,
client, database, or public wiki is changed by this integration.

Wiki source drift remains REVIEW REQUIRED against its historical October ledger;
`dev-wiki-refresh.json` records the check, without advancing that ledger.
Automated checks: 17 rounding/contract/dungeon-readiness/Lantern tests, 22 native AA tests, 15 wiki tests and the native socket compatibility fixture pass. `git diff --check` passes. The socket CLI cleanup encountered a Windows cwd lock; the unchanged fixture passed with retained build output. An overlapping wiki build invalidated the first run; its isolated rerun passes. No runtime or native full-tree build is claimed.
