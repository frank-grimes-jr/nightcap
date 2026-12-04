# Item Attunement implementation · December 3, 2026

Built: one free General AA that permanently converts one unspent point per use
into current-level focused-AA-equivalent item XP. Shared item training retains
its metadata, lore and eligibility checks. Debit, XP checkpoint, expenditure and
item progress commit in one guarded statement. Signed-text preparation and
candidate wiki sections are included.

Verified: native conversion/catalog/client-text and real item-method failure
tests; AA eligibility/ownership and family timer regressions; disposable MariaDB
atomicity/replay/drift/rollback controls; both full changed C++ translation units.
Independent review corrected dangling rank-chain collisions, full-save ordering,
pending wallet/XP checkpointing and packet order. The historical XP harness was
updated with its missing Imitate Death packet boundary; no XP formula changed.

Cut: no unrelated AA pool/rank/effect changes, new gameplay SQL or DLL changes.

Deployed: dev/test/main promotion, linked builds against both AC/STR predecessors, production activation and signed client text passed. Open: owner in-game/balance QA and public wiki publication. The older global wiki source-review backlog remains
open. Administrative wallet-only edits must be offline under the existing
authoritative-session model. See the [release candidate](../releases/item-attunement-20261203/README.md).
