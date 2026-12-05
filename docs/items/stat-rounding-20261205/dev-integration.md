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


## Follow-up integration of e49a47ba8

The later merge starts from dev54480b479, retaining the intervening THJ AA
completion and the older dev-only capacity work. Test starts from c0d9a46ec.
Feature e49a47ba8 supplies the paired FLOAT-precise public fixture, exact startup
and market timing, guarded wrappers and wiki projections. Its eight release-bound
policy/generator/header/contract files must match on both integration branches.
This supersedes the earlier two-header-only diff description for the complete dev
tree: current dev also contains the separately integrated THJ AA candidate.
The retained production/LocalDev paired binary proofs do not certify that whole
combined dev tree or install the AA candidate.

### Exact in-game QA spike — owner acceptance remains open

1. On Palwar, record an existing worn item and an existing bag item before the
   verified server update; reconnect afterward. Positive raw item AC, HP, mana,
   healing/spell bonuses, ordinary attributes and approved heroics should be
   rounded upward to multiples of five. Zero/negative values and native attribute
   boundaries126/127 remain. Compare item definitions rather than scaled totals.
2. Inspect socketed augments and the training item. Verify the same augments,
   sockets, quantities, ownership and training progress remain; no replacement or
   duplicate items should appear. Repeat after zoning and relogging.
3. Compare focus/worn/click effects and weapon damage/delay with the recorded
   pre-update values. They must be unchanged; normal focus stacking still applies.
4. With the same equipment, buffs, AA allocation and combat sequence, compare
   Nagafen in soldungb and Cazic-Thule in fearplane. Record survival, sustain,
   incoming damage and kill time; increased gear stats must not be confused with
   new spells, extra AA ranks or a different buff set. Preserve meaningful encounter
   difficulty and report regressions rather than accepting a source test as QA.
5. Check Greater Healing under the same spell/buff/AA conditions. Its formula is
   unchanged; any output difference must be attributable to the changed equipped
   item stats and existing caps/focus behavior. Do not expect an identical heal if
   equipped Healing Amount changed.

No main promotion, runtime operation, wiki publication or owner acceptance is
implied by this dev/test integration.


## Final wrapper and retention evidence integration

Feature dd8ebd4115e0e6c77169aefd4007c17b42d9f0d2 includes the v5 wrappers
and verified six-directory archive retention. LocalDev v3 activation is running,
not independently verified yet. Production v5 fresh rehearsal is staging after
storage preparation; no production gameplay deployment or player acceptance is
claimed. The existing owner QA spike above remains mandatory: Palwar's worn/bag
raw stats, augments and training progress; unchanged focus and weapon damage/delay;
controlled Nagafen/soldungb and Cazic-Thule/fearplane comparisons with identical
buffs/AAs; unchanged Greater Healing formula with changed item stats accounted for.

The eight core sources and entire bundled ops directory remain equal to package
source e49a47ba8. Its previously passing31 operator cases are not rerun when that
code is unchanged. The new v5 wrapper bindings and retention guards are checked
on both integrated branches. AA and unique dev work remain intact.


## Current AA baseline and guarded continuation integration

Feature c1793a0e5129ac2ffa0832ae2026938fdcdd0a38 includes main7339d404's
live AA documentation, fresh production catalog/preimages, versioned v7 packaging
and native-user world probe. Original rounding and bundled operators remain;
dev-only source and wiki layout/capacity text are preserved. Retained binary
proofs certify named production/LocalDev baselines plus the guard correction,
not the complete historical dev tree.

LocalDev continuation v2 and production v7 isolated preparation have started;
independent final verification is pending. Current-AA balance validation is still
running. No rounding production deployment or player acceptance is claimed.

The owner QA spike above remains: Palwar worn/bag raw stats and boundary
exceptions; unchanged augments/training/inventory; unchanged focus and weapon
damage/delay; Nagafen in soldungb and Cazic-Thule in fearplane with identical
buffs/AAs; Greater Healing's unchanged formula accounting for equipped Healing
Amount. Also check existing AA abilities and one-charge glyph ownership after
reconnect/zoning: rounding grants no AAs or spent-point refunds. Record actual
AA allocation, survival, sustain and encounter timing.

Integration checks cover v7 bindings, AA catalog/snapshot preservation, native-user
probe and both-hold continuation resolution. Eight core sources and the entire
original ops directory remain equal to reviewed package source e49a.


## Final source and retry evidence integration

Feature8ff0c022f6ff4f5d7d1e9f9700f182d93d1dac3b records actual independent
LocalDev PASS, 40 current-AA native cases, authenticated full-rehearsal retry
proof and activation gates, and the retained-public-base wiki helper. This
supersedes the preceding pending LocalDev/matrix note. Production's fresh
rehearsal remains in progress (first forward began18:54UTC); production rounding
and owner gameplay acceptance are not claimed. Public wiki preparation remains
receipt-gated and unpublished.

The original Palwar/bag/augment/training/focus/weapon/Greater Healing and
Nagafen-soldungb/Cazic-fearplane QA spike remains required with matched buffs/AAs;
the AA ownership/glyph checks remain required too. Preserve current source and
current runtime evidence as separate scopes.

Dev checks:18 v7 bindings,20 finalizer (one public native-archive fixture skipped
because integration worktrees do not contain retained artifacts),3 retry-proof
and7 retry checks. No pinned hash was relaxed or recomputed for line endings.


Concurrent dev4a7855d0/test167a33e2 Twin Grip and weapon-specific Backstab source
was merged without conflicts before push. Its source, AA policy, guide text and
separate QA remain intact. The rounding native proofs do not certify this new
combined dev tree or imply that Twin Grip is installed on production. Follow
`docs/combat/berserker-twin-grip/README.md` for its separate in-game QA; keep the
rounding comparison's AA allocation and weapon behavior fixed.
