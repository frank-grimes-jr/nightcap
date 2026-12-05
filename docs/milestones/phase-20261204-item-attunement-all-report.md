# Item Attunement full-wallet activation

Implemented one-click spending of all unspent AA points with no confirmation.
One guarded atomic update checkpoints item, wallet, both permanent spending
counters and normal/partial AA XP. Existing General rank, ownership and hotkeys
remain. The per-point XP price and item curve are unchanged; final excess is lost.

Actual native and disposable-MariaDB tests cover single-update full-wallet debit,
repeat0, metadata and drift, unsigned/overflow boundaries, rollback and uncertain
publication. Independent review corrected the signed getter snapshot and moved
closed AA-state verification directly before reopening. Source-paired final zone
17ee7fc2 retains142of144shipping inputs over exact predecessor79fe4d56. Signed
text2026120401 changes one known description line and retains149assets/URLs.

Production has a terminal deployment receipt; final independent native/client
verification is recorded in the release directory. LocalDev is unchanged. No
schema/rule/cache/client-binary migration. Existing AA ownership and progression
are hash-guarded during the stopped upgrade; no character data is restored.

The owner confirmed prior list visibility. Full exit/launcher Play, no-confirm
bulk consumption, item XP, relog, refunds and representative player acceptance
remain open. Four wiki sources are updated; public publication is separate.

Evidence and exact QA: ../releases/item-attunement-all-20261204/README.md.
