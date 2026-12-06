# Direct-heal interruption phase - December 6, 2026

## Built

A class-independent exemption for eligible original direct-heal spell-gem casts
from ordinary melee Channeling penalties and failed-stun bash interruption.
Actual stun, movement, ranged and non-gem delivery keep existing handling.
Greater Healing and other landed healing values, costs and unlocks are unchanged.
The original stock catalog constrains the feature across later expansions.

## Deliberately excluded

No speculative scroll backports, new availability, globally uninterruptable
spells, custom-content edits or healing-strength changes. Recourse, sacrifice,
HoT, Bard and mixed-effect spells remain outside this exemption.

## Evidence and limits

Three focused source tests and fourteen release-operator tests pass. Native
successors reproduce each actual baseline and replace only attack.o among 144
link inputs. LocalDev paired native casting validation passes with current
caches; production paired checks also pass with its exact current caches.
Main is merged; LocalDev and production are independently verified.
Owner gameplay acceptance remains open.
Controlled damage/casting tests are not a raid encounter or player acceptance.
The exact in-game checks, source review, classification, native and operational
evidence are in [the release directory](../combat/direct-heal-channeling/README.md).

## Documentation and release

Combat, Equipment, Features and Recent changes record live-testing source updates.
The wiki builds 624 pages and passes search checks; public publication is pending.
Installed Nightcap knowledge records verified deployment and open player QA.
LocalDev and production are deployed and independently verified.
The final receipts record the runtime; player acceptance and public wiki remain pending.
