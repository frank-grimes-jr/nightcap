# Wiki impact review · December 4, 2026

Publication is not performed by this gameplay release. Source edits remain a
prepared wiki update until an authorized public package is published and verified.

| Surface | Review result |
| --- | --- |
| Combat | Explain Light Healing's 125% floor, preserved Greater Healing/procs, held-class Kick and Frenzy. Superseded fast-heal wording is replaced in the prepared source. |
| Equipment | Explain rounded stock stats, original-stat role eligibility, four-quality heroic STR floors and preserved custom definitions. |
| Features | Link the new equipment/healing behavior from the feature directory. |
| Recent changes | Record the scoped release once, with actual deployment/acceptance status. |
| Home / Getting started | Existing goal navigation and basic instructions remain applicable; no duplicate release banner. |
| Tradeskills / Item upgrades | Recipes, ingredients, success, quality progression and Item Attunement behavior are unchanged. The updated Equipment guide owns authored stock stats. |
| Commands / Multiclass / Launcher | No command, class-slot, AA-rank or client-delivery change. Keep the currently paired signed client. |
| Raid augments / Augment audit / Custom item and zone pages | No augment or custom definition changed. The exact 2,614 target IDs have zero overlap with `wiki/catalog.json`; generated custom pages need no stat edits. |
| Loot Finder | Its production-fed public stock snapshot may reflect the new live values after deployment. Do not publish a stale candidate snapshot or present an unpublished wiki build as live. |
| Build Lab / Pets / Adventures / Titles / Travel and other guides | No model, pet, encounter, title, travel or story implementation changed. Existing QA labels remain. |

`wiki_update.py` updates only reviewed article sources and never publishes.
`wiki/check_refresh.py --ref HEAD --include-worktree` reported the existing
historical review backlog (2,817 paths at this capture). `wiki-refresh.json`
retains that result. The old global review ledger is not silently advanced.
Actual current source, native receipts and local/production deployment records
must be considered separately; historical drift is not a fresh gameplay failure.

Final source validation: 15 wiki tests and five refresh tests pass; search regression passes. The unpublished package builds 624 pages.
