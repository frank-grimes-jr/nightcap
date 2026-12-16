# Kunark healing, Rogue and mixed Monk rotation tests

December 16, 2026. Isolated native tests of [83bca4363](candidate.md).
Private QA only. Keep the prior combat candidate on hold. No confirmed
server defect warrants a damage increase or boss adjustment in this pass.

## What changed in QA

- Match pre-focus gem affordability in zone/spells.cpp. The earlier
  controller checked full spell mana or a fixed 114 for Remedy, even
  when the native cast check used a different amount. Check the existing
  spell timer and try an affordable self-heal when the preferred one
  is unavailable. Keep native CastSpell validation, cast time, recovery,
  movement, resource cost and one input per 800 or 1,200 ms decision.
- Spell 840 has zero cast time. The previous plan waited for a visible
  casting warning that never appeared. Compare ordinary triage (fix)
  with a proactive policy (guard) on Xygoz and Nexona only. Guard starts
  healing below 80% HP, 85% with acid, prioritizes Remedy below 50%,
  and considers Divine Light below 65% with a mana reserve. Fix uses
  65% and 35% respectively and retains the earlier Divine Light checks
  except for the impossible warning. Native interrupts recorded while a
  healing spell is active are distinct from rejected requests.
- Remove the artificial six-second wait after a Backstab input. Respect
  the native CombatAbilityTimer for the held classes and RoF2, plus the
  shared decision interval. A request does not guarantee a successful
  attack. On the 3,304 AA Rogue precision plan the mean damage per
  elapsed second rose from 193 to 234 and the Backstab component from
  73 to 116 with the controller fixes together. Still zero wins in 30.
  Check the visible button cooldown in connected RoF2 before assuming
  that every native opportunity is usable by a player.

## Pressure comparison

Four matched plans (Monk window, Rogue precision, Magician robe and
Necromancer robe), five seeds each. All 80 paired pulls outside these
two dragons matched across every scored field except plan name.

| Dragon | Mean survival, fix to guard | Heal starts, fix to guard | Finishes below 200 mana, fix to guard |
|---|---:|---:|---:|
| Xygoz | 85 to 72 s | 110 to 132 | 0 to 0 |
| Nexona | 305 to 260 s | 720 to 819 | 12 to 16 |

Use ordinary triage for follow-up. Across all 12 guard plans on Xygoz,
silence covered 35.5% of sampled states and 45/60 fights ended silenced.
Only one heal interruption was recorded in 500 starts. On Nexona acid
was active at all 60 endings and accounted for 23% of measured incoming
HP loss. 22 interruptions in 2,574 heal starts. Neither dragon was beaten.
Test legal pre-pull mitigation and resistance options before changing
damage or recovery. The observations do not isolate the cause of death.

Among Warrior/Cleric caster plans at 800 ms, Magician won 2/30,
Necromancer 1/30, Enchanter and Druid 0/30. Respectively 20/28, 21/29,
16/30 and 19/30 deaths ended below 200 mana. At 1,200 ms Magician won
1/30 and 9/29 deaths ended low. Compare mana spent per successful cast
and survival at equal offensive cadence before boosting caster output.

## Mixed Monk tests

Keep the current exclusion pending more evidence. The separate test
build allowed pet, spell offense and Backstab bonuses while keeping Monk
strikes and healing unchanged. Its damage gains did not translate into
more victories. The 800 ms Monk/Cleric/Necromancer already exceeded
the Warrior/Cleric/Monk benchmark in raw DPS on the shared budget.

| Monk/Cleric third class | 800 ms DPS current / experiment | 1,200 ms DPS current / experiment | 800 ms wins current / experiment |
|---|---:|---:|---:|
| Rogue | 237 / 299 | 144 / 185 | 0 / 0 |
| Magician | 269 / 316 | 214 / 290 | 0 / 0 |
| Necromancer | 349 / 371 | 264 / 287 | 4 / 3 |

30 pulls per cell and build. No shared-budget mixed wins at 1,200 ms.
The small number of wins cannot establish a penalty from the bonus.

1. mix and alt prioritized Monk attacks and purchases. The controller
   left no room for Rogue inputs or paid nukes. Retain these diagnostics
   only to reproduce the problem.
2. rmix and ralt reserve a decision for an available Backstab or an
   affordable offensive spell opportunity up to once per 12 seconds.
   Healing and native constraints still apply. Backstab requests alone
   yielded no frontal Backstab damage because the original ordering
   exhausted the budget before Chaotic Stab.
3. bmix and balt interleave third-class and Monk AA lists and prioritize
   offensive prerequisites, defense, pet and healing ranks. Verified
   rank 287 for Rogue and 12706/12707 for all six shared-budget pairs.
   Rogue Backstab reached 33 DPS at 800 ms with existing bonuses.
   Test sustained defensive cooldowns next, including the loss of
   Warrior defenses when replacing Warrior with Monk.

## Evidence and limits

52 plans, level 60, five paired seeds (11–15), 900 second limit, six
individual VP opponents. 65 wins, 1,475 deaths and 20 timeouts. Wins
per 260 fights were Silverwing 35, Phara Dar 12, Xygoz 0, Druushk 6,
Nexona 0 and Hoshkar 12. These totals include repeated controls and
experiments. Do not compare aggregate wins to the previous roster.
Human movement, adds, client latency and connected acceptance remain open.

Use [plans and purchases](pressure-plans.csv), [trials](pressure-trials.csv),
[summary](pressure-summary.csv) and python -B docs/qa/kunark/check_pressure.py.
Follow the [role baseline](roles.md) and match source plan gear, sockets
and flags. Mixed profiles use Human Monk allocation 52 with 20 stamina,
Donal's boots, and Adamantite Club for casters or Fester for Rogue.
Disable Warrior disciplines and enable Mend on mixed runs. Native budget
spent was 3,402 except the two unmixed precision plans at 3,304.
The controller checked equipment, AA costs, active preparation and
minimum action gaps. Input cadence does not change server cooldowns.

[Private probe changes](pressure-probe.patch) show window to pressure
and pressure to rotation, plus the interruption hook. Use fix16 for
all, pressure16 on the two pressure dragons except fix plans, hybrid16
for mixed builds. [Alternate probe](pressure-mixed.patch) applies only
to alt, ralt and balt on the isolated instrumented sources. No server
overlay edits. SHA256 prefixes for pressure, alternate, rotation and
alternate rotation are c22e8a8c8fe4, 2ca70b370d52, f37a07ef4234 and
203af09bc4e4. Private logs compressed and verified. Fixtures cleared,
item rows and original cache restored, workers stopped. LocalDev read
back expansion 0 and caps 50. No shared releases, reload, client pairing,
Classic, custom content or boss edits. No player-facing wiki impact.
Existing wiki review backlog remains open.
