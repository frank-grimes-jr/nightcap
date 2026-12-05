# Native stat-rounding comparison

This is a bounded diagnostic of the December 5 data-only rounding policy, not
player acceptance, universal build parity or certification of every expansion.
`scope.json` identifies the exact captured catalog. `prepare.py` creates private
inputs outside Git; `run_native.py` runs the two arms sequentially in the isolated
public-content fixture. `analyze.py` produces the public aggregate `results.json`.

The 210 matched cases per arm cover ordinary, pre-raid and raid Paladin/Warrior,
raid Cleric/Warrior, full legal healing augments, dual-wield Warrior/Monk and rear
Rogue/Warrior. Forty full-AI Nagafen encounters compare five seeds for each of
four build cohorts and two healing selections. The observed worn-definition
cohort is an earned-gear stress on a synthetic legal Human Paladin/Warrior, not
the actual character's creation, AA selection or instance-specific bonuses.
Its raw inventory, test inputs and raw results remain private local artifacts.
Do not treat that cohort as a pre-boss acquisition path.

Training-only Power Source occupancy is legal but contributes no gear bonuses;
that occupied slot is excluded from stat-bearing equipment, following current
`zone/bonuses.cpp`. The full melee-only harness also omits unaugmented zero-stat
ammo, asserting all 24 rounded fields are zero. The pressure and melee component
harnesses retain that ammo slot. No live inventory is changed.

Both arms load actual native item caches built from the captured versus rounded
24-field vectors for 123 definitions. No synthetic item-policy overrides are
used. Nonpositive stats and unrepresentable signed primary-attribute boundaries
remain unchanged. Damage, delay, effects, skills, AA ranks and NPC content are
unchanged. Native pressure is a controlled incoming-primary-attack diagnostic;
full AI is a separate fixed arena and controller, without human positioning or
room execution. Paired seeds can diverge after a stat-dependent combat decision.

The retained Classic shipping combat diagnostics include the deployed heal and
held-class attack corrections. A whole-link comparison against current production
shows only `aa.o` and `advanced_loot_inventory.o` changed for Item Attunement.
The exact combat/stat functions are reused; this is not a fresh reproduction of
the complete current production executable or an attunement-instance test.

## Native cache ABI

`item_layout.cpp` and `build_layout.py` compile against the actual retained shipping
source root, flags and production/LocalDev VFS overlays. Both independently yield
ItemData size 1332 and ID offset 440, with typed offsets for all 24 fields. The
primary seven fields are signed bytes; the other fields are signed 32-bit values.
The initial wrong-root 1324/432 probe was withdrawn. Corrected layout receipts
record source/header/compiler/zone provenance and actual isolated cache checks.
The LocalDev layout compilation uses its own VFS/zone; the receipt's fixture
cache check still uses the production loader. Actual environment cache validation
is a separate release gate, not implied by the compile result.

Reproduction uses only `nightcap-qa-build-20261127` and
`nightcap-classic-balance-db-20261204`, never the active game. `recover_fixture.py`
refuses an already existing schema and verifies the pinned public dump. The runner
requires empty accounts, character data and spawn2, the exact isolated DB endpoint,
disabled automatic database updates and pinned loaders/binaries. It writes only
scoped synthetic memberships/timers and the selected item definitions.
