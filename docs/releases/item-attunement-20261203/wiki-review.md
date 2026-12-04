# Wiki impact · December 3, 2026

Gameplay and signed client delivery are verified after AC/STR. Public wiki publication remains pending and owner QA stays open. No old approval is reused.

The review covers all authored guides, Home/Features/commands, generated item and
zone pages, catalog values, release labels and Recent changes. Four articles need
changes: Item upgrades owns full conversion instructions; Multiclass owns AA
discovery; Features links the new departure from Classic; Recent changes records
the dated candidate. The four source sections now say **Live testing** with owner acceptance open. They remain unpublished.

Home's existing goal paths remain correct and do not advertise a candidate. The
existing `#itemxp` command is unchanged. No item/zone definition, acquisition path,
quality cost, generated catalog value, reward or combat AA rank changes. No other
guide, command or release label needs a mechanical change. All unchanged content
and private operational/source ledgers stay private.

`tools/prepare_item_xp_aa_wiki.py` applies four scoped sections without replacing
existing prose, both to this repository's article mirror and to a copy of the
actual retained public source:
`E:/EQ_Local_Dev/artifacts/ascended-seven-20261127/wiki-public-candidate/wiki`.
The candidate staging copy is under `artifacts/item-attunement-20261203/wiki`.
It has not been published. Recheck the actual public predecessor before any future
publication; the separately pending Raid wiki update is not assumed published.
Both builds contain631public files. Exactly four guide pages and search change;
626outputs are byte-identical, with no additions or removals. Repository tests20,
current-public-source tests19 and both Node search checks pass.

Run `wiki/check_refresh.py --repo THIS_CHECKOUT --ref HEAD --include-worktree`.
The inherited October 24 global ledger still reports REVIEW REQUIRED for historical
source drift. This scoped review does not advance it or claim those unrelated
changes have been reconciled. The JSON output is retained in this directory.
