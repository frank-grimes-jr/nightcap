# Direct-heal melee interruption — December 6, 2026

Implementation and validation in progress; not yet deployed.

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

## Validation and release gates

1. Demonstrate the existing failure with the unmodified source and native build.
2. Exercise the actual changed melee paths and ordinary cast completion on paired
   current binaries. Cover all shared fast heals, Greater Healing, group/pet
   direct heals and future-level controls, along with each excluded delivery.
3. Separate stationary hits, movement without hits, movement plus hits, failed
   bash stun, actual stun, silence and cancellation. Keep existing rule-off,
   NPC/bot, hostile-spell and duration-heal controls.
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

Operator and native evidence belong in `ops/` and `native/`. A source commit or
native test pass is not a deployment receipt or owner gameplay acceptance.

## Recovery

Use a fresh guarded binary-only release based on the then-current live state.
Do not replay an uncertain activation, kill an individual production zone, or
restore an old player snapshot. Retain predecessor binaries, backup and receipts.

## Wiki impact

Combat owns the interruption rules. Equipment's healing guidance and Features
need a short link, and Recent changes needs the dated change once deployed.
Commands, home, item/zone catalogs, acquisition guides and expansion labels have
no new mechanic or numeric change. Preserve all current rounding, AA and Twin
Grip guidance. Wiki source maintenance does not authorize public publication;
retain the historical refresh ledger backlog and separate player QA status.
