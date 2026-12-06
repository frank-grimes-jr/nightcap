# Direct-heal melee interruption — December 6, 2026

Deployed to LocalDev and production after paired native validation; both runtimes independently verified. Owner in-game acceptance remains open.

The owner authorized the applicable THJ follow-up after the all-class spell
availability audit, including test validation, main promotion and deployment.
The [March21,2025 THJ note](https://github.com/P1xt/thj-wiki/blob/c83d409370343adb30eb0e7e57b0e1149af7e6fa/changelog-2025-03.md#L118-L151)
exempts cast direct heals from melee interruption while preserving movement,
stun and silence interruption. This implementation deliberately scopes the
benefit to stock spell-gem heals rather than changing every delivery source.

## Behavior contract

- Player clients with the existing `Spells:NightcapTHJBehaviors` rule enabled
  receive protection while casting an eligible stock spell from a spell gem.
- Eligibility covers beneficial, instantaneous direct healing, including group
  and pet heals. It is class-independent and applies to eligible later spells
  when their existing acquisition, class and level gates permit casting.
- Ordinary melee damage does not add a Channeling interruption penalty. A bash
  whose stun roll fails also does not interrupt through its separate fallback
  roll. Actual stuns retain their existing interruption behavior.
- Movement, silence, manual cancellation and other existing cast restrictions
  remain. The change does not make spells globally uninterruptable.
- HoTs, songs, lifetaps, sacrifice/recourse or other mixed-effect heals, custom spell identities, item clicks,
  activated AA delivery, procs, NPCs and bots retain their existing behavior.
- Healing strength, Greater Healing, mana costs, cast/reuse times, focus effects,
  sympathetic healing, ranks, item definitions and expansion unlocks stay intact.
- Arrows, thrown weapons, environmental/self damage and hostile spell effects
  retain their existing handling; the exemption requires a real melee attacker.

This improves the chance that an eligible heal lands under melee pressure;
increased realized healing is intentional. It does not change healing per landed
cast, remove incoming damage, prevent stuns or establish equal class/build power.

## Source validation

Three compiled source regression tests pass, including the unchanged shipping
baseline's interruption contrast and movement success/failure with and without
hits. The same 1,570 canonical positive-HP entries classify identically in both
captured catalogs: 687 eligible, 723 duration/buff, 52 Bard, 14 recourse,
5 discipline/combat skill and 89 mixed/harmful entries. These counts cover all
captured levels and include unavailable markers; they do not grant access or
represent the number of Classic spells. Full input pins and lists are in
`local-classification.json` and `production-classification.json`.

## Validation and release gates

1. Demonstrate the existing failure with the unmodified source and native build.
2. Exercise the actual changed melee paths and cast completion on paired current
   binaries for shared fast heals and Greater Healing. Review group/pet and
   future-level eligibility against the captured catalog and extracted source;
   their legal in-game casting remains part of the explicit owner QA checklist.
3. Separate stationary hits, movement without hits, movement plus hits, failed
   bash stun and actual stun in native tests. Retain rule-off and delivery
   controls. Source tests and unchanged-path checks cover additional exclusions;
   silence, manual cancellation and full client behavior remain owner QA.
4. Verify identical landed healing/mana/Greater Healing and sympathetic behavior.
   Preserve sample limitations and label controlled pressure separately from
   full encounter or human acceptance.
5. Reproduce each environment's actual native baseline, preserve the newest
   rounding and Twin Grip inputs, rebuild only affected units, and authenticate
   the resulting binary. No SQL, item/spell cache or client package is expected.
6. Promote feature→dev→test with [in-game checks](QA.md). Only validated content
   proceeds to the already-authorized main/production rollout. Back up current
   state during supported maintenance, verify preserved caches/data/client,
   twelve workers, access reopening and an independent post-deployment check.

Paired native checks pass on both current target cache pairs: 100,000 casting
attempts across four diagnostics, with preserved healing per landed cast.
See [native results and limitations](native/README.md). Fourteen guarded
operator tests and direct CLI smoke checks also pass.

Operator and native evidence belong in `ops/` and `native/`. A source commit or
native test pass is not a deployment receipt or owner gameplay acceptance.

## Recovery

Use a fresh guarded binary-only release based on the then-current live state.
Do not replay an uncertain activation, kill an individual production zone, or
restore an old player snapshot. Retain predecessor binaries, backup and receipts.

## Wiki impact

Combat documents the interruption rules. Equipment and Features link to that
guide, and Recent changes records the deployed behavior as live testing.
Commands, home, item/zone catalogs, acquisition guides and expansion labels have
no new mechanic or numeric change. Preserve all current rounding, AA and Twin
Grip guidance. Wiki source maintenance does not authorize public publication;
retain the historical refresh ledger backlog and separate player QA status.

## Deployment evidence

Release source `992f1d61` passed dev PR562, test PR564 and main PR565.
See [LocalDev verification](local-verified.json) and
[production verification](production-verified.json). Both retain twelve workers,
current player/saved state, items/caches, AA, rules and signed client2026120602.
No new client download is required. The current THJ behavior rule is enabled.
The public wiki is not published by this gameplay deployment.

Committed verification JSON files are review copies. Immutable raw receipts and
their byte-exact hashes remain in the retained local and production stages; use
those original files for operator authentication.

The final wiki build has 624 pages. Link/anchor/private-payload and search checks
pass. The refresh checker still flags the historical October 24 review ledger
backlog; it was retained, not silently advanced. Public publication is pending.
