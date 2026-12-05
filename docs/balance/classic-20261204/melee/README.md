# Classic physical progression diagnostics — 2026-12-04

These are isolated diagnostic adapters, never deployable game binaries. The current
baseline is the Item Attunement successor `cc1dfc09331f9fc91e18d9c73579c5a9bbf915bf7fb32bef77e36889d5d8920c`.
The builder verifies every retained production link input and reproduces that hash.
All execution uses the separate `nightcap_classic_balance_20261204` fixture with
zero accounts and character rows; synthetic multiclass IDs are 925001–925035,
926001–926004 and 927001–927004. No active LocalDev or production writes occur.

## Component selection

`make_input.py` prepares 35 real-creation, stock acquisition profiles across five
progression stages, with legal AA-off/on and five RNG seeds. `run.py` isolates each
before/after pair in a fresh native process. Native attack rounds, weapon procs,
timers, skill packets and damage mitigation run unchanged. Targets retain their
stock defenses but receive diagnostic health; these are damage component controls,
not encounter wins. Early-stage final inputs use stage-appropriate opponents;
the earlier A/C runs used a level-48 target and support matched scaling only.

`strength_options.py` compares item-only heroic STR floors on original stock gear
with at least 5 STR, preserving stronger existing values. The selected D option
uses Normal/Enchanted/Legendary/Ascended floors **5/5/10/10**. One-seed selection
measurements on raid AA-on gear:

| Build | Shipping DPS | D DPS | Heroic STR |
|---|---:|---:|---:|
| PAL/WAR shield | 97.09 | 133.71 | 64 → 125 |
| ROG/WAR piercing | 178.31 | 262.80 | 53 → 115 |
| WAR/MNK dual | 1615.17 | 1744.38 | 53 → 115 |

This is meaningful weapon progression without multiplying the already strong
Monk button formulas. C's raid Palwar/Rogue increases were substantially larger;
A was rejected as excessive. These builds have different class mechanics and
are not claims of class parity. Full encounters provide the next validation gate.

### Archery scope correction

Earlier A/C bow rows accidentally used the scripted damage entry point and must
not be cited as normal archery. The corrected probe supplies normal launch item
identifiers, actual native weapon damage and ammo slot. `strength_d_normalbow`
contains the corrected rows. Raid normal bow DPS was 13.09 AA-off and 32.94 AA-on;
pre-raid Ascended was 6.88 and 15.64. Ranger owns Archery Mastery 3 and Bow Mastery
1, spending 92 points in the legal available offensive cohort. D correctly leaves
bow damage unchanged. This controller does not model ammunition consumption,
flight, ranged weapon procs, kiting or hDEX-optimized body gear. No bow gameplay
change is selected from these measurements.

## Confirmed held-class handler defects

`kick_control.py` uses legal primary PAL/WAR and WAR/PAL creation with the same
gear. Shipping held-Warrior Kick starts 31 timers but produces no damage calls;
primary Warrior produces 121 calls and 1591 skill damage. The combined candidate
produces 121 calls and 1591 damage for both class orders, without changing ranks.

`frenzy_control.py` is explicitly a synthetic same-stat class-order branch control,
not a legal primary Human Berserker character. Shipping held-Berserker produces
31 Frenzy calls and 421 damage; primary Berserker produces 68 calls and 1107 damage.
The combined candidate produces 68 calls and 1107 damage for both orders. The
parent's source/handler regression suite separately verifies preserved chance,
cap and riposte behavior. Candidate output stage labels mean empty item-policy
before/after arms on the same candidate executable, not source before/after.

## Full native encounters

`full/build.py` rebuilds the native runtime adapter from current retained source;
`full/pair.py` links identical adapters against the production-shaped candidate.
`full/make_cases.py` specifies W/P/M, W/CLR/WIZ, W/P/ROG and the user's two-class
Palwar control. All use pre-boss stock gear, real creation, legal allocated AAs,
earned focus jewelry, two healing choices, AA-off/on and five paired seeds against
Nagafen, Cazic-Thule, Innoruuk and the Eye. No tested boss rewards equip their
own challenger. Cazic's actual spawn removal of spell808 is reproduced explicitly.

Native client processing, spell casts, interruption, NPC AI, combat skills,
heal-on-hit AAs, mana and finite combat time run normally. A fixed controller and
arena do not model entire rooms, travel, assist chains, all quest scripts or human
execution. Preserve deaths/timeouts in reports. Palwar's two-class outcome is a
healing control, not a three-class parity comparator. Legal focus verification
measures Greater Healing 3000→2550ms, Light Healing 2000→1700ms, Superior Healing
3500→2975ms and Ice Comet 5000→4250ms on the appropriate equipped cohorts.

Artifact root: `E:/EQ_Local_Dev/artifacts/classic-balance-20261204/melee/`.
Each component receipt pins binary and per-case inputs/outputs. Full native runs
retain raw compressed outputs, exact AA purchases, equipment, cast times, damage
ledgers, terminal outcome and traces. These results are automated evidence only;
deployment and player acceptance belong to the parent release record.

## Final component matrix

The exact final item-policy SHA-256 is
`9671fe4ccc3829579d49609003ee9702e968183ba7962fa22422e40c23b7cd1a`.
`final-combined` contains 350 paired cases / 700 rows, five seeds in every cohort,
using the combined effects/held-class fixes. All 50 normal-bow pairs are exactly
unchanged, and every damage ledger reconciles with total damage. Raid AA-on means:

| Build | Shipping DPS | Candidate DPS | Actually spent AA |
|---|---:|---:|---:|
| PAL/WAR shield | 90.25 | 123.51 | 60 |
| PAL/WAR two-handed | 75.00 | 111.14 | 60 |
| ROG/WAR, rear positional control | 176.89 | 259.90 | 126 |
| WAR/BER two-handed | 101.13 | 171.06 | 60 |
| WAR/MNK dual | 1610.26 | 1736.48 | 88 |
| WAR/MNK two-handed | 1602.11 | 1697.60 | 88 |
| RNG/WAR normal bow | 27.91 | 27.91 | 92 |

The Frenzy cohort includes the confirmed held-class fix as well as gear. These
component allocations differ intentionally from the 200-point full-encounter
defense/healing/offense cohorts. Bow AA-off averages 12.66 DPS in the same raid
contact controller; this pass does not tune archery.

## Encounter controller audit

Keep `full-final` (640 outcomes) as version1 evidence. Investigation of Rogue
timeouts found the inherited controller repeatedly cast pure Stun216 at bosses
with native `SpecialAbility::StunImmunity` (15). This wastes casts a prepared player
would avoid. Version2 corrects diagnostic spell selection only: a WPM/Palwar
controller skips Stun216 on a stun-immune target or a target above its verified
level55 maximum. It does not change NPCs, player spell data or game source.
Version2 reruns 240 focused legal-AA melee outcomes plus20 augmented stress cases
with otherwise identical inputs. The caster controller is unaffected.

Rogue also remains in normal solo frontal positioning. The current source's
`TryBackstab` uses Chaotic Stab minimum damage there, without double/triple strikes;
rear positioning or a successful legal frontal-normal-backstab effect unlocks the
other branch. A rear-position component control must not be presented as solo
boss performance. Version1 Nagafen example: 71 backstab requests/calls,32 hits and
1776 backstab damage over300s, plus11247 autoattack damage; boss20104/32000HP remains.
This confirms execution of the legal skill, not a missing packet or timer.

`full/diagnose.py` separates native damage types, casts, control time, remaining
resources and bossHP. Time occupancy is estimated from500ms snapshots. Native
HealDamage often supplies spell65535, so its requested/effective heal ledger cannot
by itself assign every heal to a named proc. Exact Paladin and sympathetic channel
verification belongs to the parent's isolated native controls; do not relabel all
non-cast healing as a specific AA from the encounter ledger.

Later-progression augment stress uses20 current socketed augments on the same
pre-boss W/P/M hosts, with the same200 requested/198 actually spent AA cohort.
This is not maximum-AA or full-pool exhaustion. Fresh production SELECT-only
route capture at2026-12-04T14:25:17Z verifies Singed Goblin Eye, Decayed Froglok Eye
and White Dragon Scales; the existing healing recipe and Vox-only Frostbound Pearl
exclude the tested Nagafen's own rewards. Original fixture spawn2 stays empty.
