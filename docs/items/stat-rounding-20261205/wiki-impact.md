# Wiki impact · Existing equipment rounding

Candidate article sections cover Equipment, Features and Recent changes. Only
`wiki_update.py --deployed`, after the release-specific verified production receipt,
may refresh public values. It pins the exact approved public item snapshot and
rounding policy hashes; plans every catalog update before writing any article.
No raw database rows or operational evidence enter generated player pages.

The projection audit covers:

- 392 Hunt definitions and 14 Chapterhouse rewards in `wiki/catalog.json`.
- 100 reachable Lantern rewards in `wiki/last-lantern-catalog.json`. Preserve this
  exact public membership; the native 128-definition catalog is not the public pool.
- 16 raid augments rendered from `config/classic-raid-augments.json`. Gameplay
  config stays untouched. A separate `wiki/raid-augment-stats.json` is created
  only after deployment; it overrides existing approved stat keys only. The
  renderer rejects config hash, ID or field-scope drift. Effects, lore, names,
  drop sources and chances continue to come from the unchanged config.
- Four authored Ashen tables, items961020–961023. Exact item ID and known stat
  label guards allow only integer stat-cell replacements; source text is retained.

All 24 approved fields have case-insensitive label mapping, including Armor
class/AC, Mana/mana, ordinary and heroic attributes, and heroic resistance labels.
Normal resistances, weapon damage/delay, percentage bonuses and other values stay.
The updater preserves recipes, sockets, reachable fits/grades, source routes,
training rules and public links, and refuses missing snapshot IDs. Repeated
refreshes are idempotent. No public catalog files were refreshed during this audit.

Build Lab reads Hunt catalog values when rebuilt; its scheduling and combat model
remain diagnostic. Loot Finder uses its separate normal production public
projection, which must be recaptured after verified deployment, never replaced
with this candidate snapshot. Home navigation, commands, adventures, travel and
encounter behavior need no mechanical change. Combat formulas and Greater Healing
are unchanged; equipment totals can increase.

Targeted regressions cover the previously omitted Lantern values and rendered
page, protected fields/public membership, label variants, raid projection drift,
Ashen table identity/shape and complete projection planning. Current-source wiki
build/refresh and final deployment/publication verification remain separate gates.
The historical global source-review ledger is not advanced by this scoped review.
Neither public publication nor owner gameplay acceptance is claimed.

Freshness audit against the retained pre-AA production preimages: all519 overlapping public IDs
match the pinned initial snapshot on all24 before-fields, with zero differences.
The remaining7 public IDs are unchanged by policy: 940224, 940520, 963208, 963213, 963214, 963215, 964057.
Retained preimage SHA256: `1f62b47f12a802c52baf70021eed1378ddebba6b158ce2a451bc66c63df37b25`.
The later December 5 AA capture has preimage SHA256
`94d0efdaa10865611d27d0031866934de640eb233ff139a104b29593eeb5d347`.
Its 216,965 target rows and column definitions are identical to the retained
pre-AA target projection. The added, unchanged AA ring is outside this public
catalog overlap. Preserve the latest main branch's live AA articles and labels.

Validation: all7 targeted projection tests and15 existing wiki tests pass.
