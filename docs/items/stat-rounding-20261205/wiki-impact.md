# Wiki impact · Existing equipment rounding

Repository article sections cover Equipment, Features and Recent changes. Only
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
refreshes are idempotent. Repository catalog projections were refreshed after independent production verification; this is not static public wiki publication.

Build Lab reads Hunt catalog values when rebuilt; its scheduling and combat model
remain diagnostic. Loot Finder uses its separate normal production public
projection. Its existing timer captured the rounded production values at 19:51 UTC on December 5; all 19 displayed fields match six sampled items. See `loot-public-after.json`. The five heroic resistance fields are outside the existing Loot Finder UI. This projection was not replaced with a candidate snapshot. Home navigation, commands, adventures, travel and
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

## Completed package review

The separate public-source candidate v2 reproduces the retained 631-file AA base
before applying rounding. Its 12 source changes include two numeric fixture pins,
advanced only after complete approved-stat and protected-data comparison. It
builds 631 public files; 525 outputs change through item/catalog pages, search
and the three guides. Node search and eight helper tests pass. The 24 site tests
retain exactly two inherited combat-language failures and the unchanged existing
label inventory; the new prose and numeric tests pass. These are not 24 passing
tests. See `wiki-review-final.json` for hashes and retained v1 failure scope.

Repository wiki checks: 28 tests, zero failures, eight platform/environment skips.
The October24 global source ledger remains REVIEW REQUIRED at source
`8aabeee320c0d6f7ce27cadd4606ab3135e0f89f`, including worktree changes; its full
report is `wiki-refresh-final.txt`. No unrelated ledger entries were advanced.
The static public wiki remains the independently verified November27 release.
The new package is BUILT_NOT_PUBLISHED. Player acceptance remains open.
