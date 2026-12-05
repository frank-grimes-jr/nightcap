# Existing gear rounding · December 5 phase report

Implemented a single 24-field upward-rounding policy for existing and future copies
of stock/custom equippable gear and augments. The release changes 216,965 definitions among 269,661 eligible LocalDev
definitions (269,662 on production, including the unchanged AA ring). Source exclusions no longer prevent owned Valorium or custom
rewards receiving rounded stats. No player inventory rewrite is involved.

Validation completed: policy and stock/bootstrap regressions; ten synthetic MariaDB
migration, rollback and atomic-failure cases; independent source review; and wiki
projection checks. The 420 pre-AA native cases remain historical; a separate
36-case current-AA matrix and four controlled Mana Blaze landings retain their
outcomes and limitations in
`docs/items/stat-rounding-20261205/balance/current-aa/RESULTS.md`.

Both environments completed isolated forward/replay/rollback/forward rehearsals
and independent runtime verification. Each changed 216,965 definitions. LocalDev
verified 324,798 cache records (107,833 unchanged); production verified 324,799
(107,834 unchanged), including the additional unchanged AA ring. Exact source
roles and environment-specific receipts remain in the release-status record.

Preserved exceptions: native primary attributes126/127 cannot round upward safely;
292existing out-of-range primary fields are retained and listed, not silently fixed.
Calculated totals may remain uneven. No full-build parity or human QA claim.

[Scope and evidence](../items/stat-rounding-20261205/README.md)

## Completed release evidence

Deployed to LocalDev and production after paired native reward-contract tests, forward/replay/rollback rehearsals, full typed-cache/content checks and independent post-open verification. Both runtimes have 12 verified workers, open admission and zero checked native/quest/database errors. The 420 pre-AA combat cases are historical evidence; a separate 36-case current-AA matrix completed against the AA shipping baseline, with outcomes and limitations retained in its report. Four additional controlled Mana Blaze cases verify native landing and resource scaling; interrupted raid casts are retained separately. Production preserves the current AA world, loader, client and character data. Player acceptance and public wiki publication remain open.

See `local-verified.json`, `ops/production-verified.json`, `production-paired-v7-prepare-status.json` and `balance/current-aa/matrix-result.json`, `balance/current-aa/mana-blaze-result.json` and `balance/current-aa/RESULTS.md`. Each environment changed 216,965 definitions. LocalDev verified 324,798 cache records (107,833 unchanged); production verified 324,799 (107,834 unchanged), retaining the additional AA-release item. These are separate environment receipts, not identical cache snapshots. `balance/RESULTS.md` retains the historical pre-AA measurements. No universal build parity, all-content solo or player-acceptance claim is made.

Source roles remain distinct: rounding delta `e49a47ba8f0f845341b23c0a5698176b244cb93b`; retained AA native base `32313f239e7a385b71d6095b8b42b5d07689904a`; live AA evidence `7339d404990a5631cfc3f9787888570dc1be65ba`; reviewed packaging `4c4e7ce1a5124e50bbb51ac1eb0ffa5f54934fbc`.
