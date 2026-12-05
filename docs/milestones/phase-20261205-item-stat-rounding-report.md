# Existing gear rounding · December 5 phase report

Implemented a single 24-field upward-rounding policy for existing and future copies
of stock/custom equippable gear and augments. The candidate changes216965of269661
eligible definitions. Source exclusions no longer prevent owned Valorium or custom
rewards receiving rounded stats. No player inventory rewrite is involved.

Validation completed: six policy tests; ten synthetic MariaDB migration, rollback
and atomic-failure cases; stock/bootstrap regressions; independent source review;
fifteen wiki checks; 420 native cases; and separate LocalDev/production full-cache
forward/replay/rollback rehearsals. Each cache checks 324,798 records, with 216,965
changed and 107,833 unchanged. Runtime verification is a separate gate. Source is on dev/test;
main and runtime deployment status live in the release-status record.

Preserved exceptions: native primary attributes126/127 cannot round upward safely;
292existing out-of-range primary fields are retained and listed, not silently fixed.
Calculated totals may remain uneven. No full-build parity or human QA claim.

[Scope and evidence](../items/stat-rounding-20261205/README.md)
