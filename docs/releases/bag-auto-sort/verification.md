# November 29 verification

| Check | Result |
|---|---|
| Source integration | Local dev `6f087fe3c`, test `28b901627` and main-based feature `15c9fabb7` each passed the planner and storage fixtures. |
| Zone command | Compiled the command translation unit with Clang 22, EQEmu headers and Emscripten on all three source bases. A production Linux zone link and startup are pending. |
| Layout | Each lane passed the same 500 seeded layouts, compared against all legal permutations. Checks include repeat-sort stability, uniqueness, bag size and category order. |
| Persistence | MariaDB 10.11.4 InnoDB bootstrap executed the production compound SQL. Full-bag rotation, quantities, instance metadata, another character's rows, stale input, collision, interrupted staging and rejection inside an existing transaction passed. Runtime MySQL client verification remains pending because loopback TCP was denied. |
| Wiki | 20 article and refresh tests passed. The retained November 27 public source produced 631 candidate files. Only Equipment, Commands, Recent changes and the search index differ from its release archive. No publication. The historical refresh ledger still reports review required. |
| Maintenance | Six reviewed source fingerprints verified. The tested reference update is packaged in `nightcap-development.patch`. Installing it in the protected user directory is pending. |
| Deployment and acceptance | GitHub denied branch creation through its integration. Direct Git networking and OVH SSH were unavailable. LocalDev's Docker endpoint was unavailable. No running zone, player inventory or client install was modified. Manual QA is pending. |

The [in-game QA checklist](README.md#player-qa-after-deployment) covers open bag display, specialist containers, equipped gear, full bags, augments, charges, refusal conditions and persistence after camp.
