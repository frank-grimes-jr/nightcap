# Melee and native encounter decision

The final candidate is suitable as a **bounded Classic progression and confirmed
handler-fix release**, alongside the parent's healing, cap and preservation gates.
It is not evidence of universal solo raid viability or class/build parity. Do not
increase the selected STR floors further to erase differences in class mechanics.

The selected stock STR >= 5 heroic floors are 5/5/10/10, retaining stronger existing
stats. Final source-paired component testing covers 350 cases/700 rows across five
progression stages and five seeds. Raid AA-on mean DPS increases Palwar 90.25→123.51,
rear-position Rogue 176.89→259.90, WAR/Berserker 101.13→171.06 and WAR/Monk dual
1610.26→1736.48. The Berserker result includes the confirmed held-class extra-round
fix. All 50 normal archery pairs remain exactly unchanged. Every native damage
ledger reconciles. Existing Monk skill mechanics were not multiplied.

Actual native handler controls confirm held Warrior Kick now executes the same
121 requests/damage calls and 1591 skill damage as primary Warrior in the matched
120s control. Held Berserker now executes 68 Frenzy calls/1107 damage, matching the
primary branch, versus 31/421 before. The Berserker class-order control is explicitly
synthetic; all progression and full-encounter cohorts use valid creation choices.

## Encounter audit and final cohorts

The original 640 native outcomes remain archived. Two diagnostic weaknesses were
corrected before judging progression: ineffective Stun216 casts against native
stun immunity, and a Rogue AA allocation that omitted currently legal Seized
Opportunity. The first correction reruns 240 outcomes with identical inputs and
immunity-aware casting. The second is an additional 80-outcome matched frontal
Rogue allocation, spending exactly 200 points with Seized Opportunity 9, Triple
Backstab 3 and the remaining legal healing/defense priorities. Availability and
ranks are unchanged; these are character allocation choices.

Final legal-AA cohorts each contain 40 outcomes per source arm: four bosses,
Greater/Superior versus Light healing, five seeds. The caster controller was
unaffected by the stun correction and retains its source-paired original results.

| Cohort | Shipping outcomes | Candidate outcomes |
|---|---|---|
| W/P/M, 198 AA | 27 wins, 13 deaths | 36 wins, 4 deaths |
| Palwar, 198 AA | 12 timeouts, 28 deaths | 23 timeouts, 17 deaths |
| W/P/ROG frontal priority, 200 AA | 5 timeouts, 35 deaths | 20 timeouts, 20 deaths |
| W/CLR/WIZ, 200 AA | 5 wins; remaining deaths | 12 wins; remaining deaths/timeouts |

Timeout means alive at the fixed 300s boundary, not an encounter win. The two-class
Palwar is a user healing control, not a three-class parity comparator. These are
pre-boss focused stock loadouts; none equips the tested bosses' own rewards.
Prepared HasteII/III, healing and mana focuses are actually equipped and measured.

The stronger fast heal improves concrete survival: Palwar Light at Innoruuk moves
from0/5 survivors to5/5, and at Eye from0/5 to3/5. W/P/M Light moves Nagafen3/5→5/5,
Cazic1/5→3/5 and Eye0/5→4/5 wins. Some individual paired paths worsen, including
Palwar Greater Nagafen4/5→3/5 surviving timeouts. No mechanical healing reduction
was identified; native sequences diverge as healing, attacks and interruption
timing change. Five seeds do not support a claim that every outcome improves.

## What remains unresolved

Frontal Rogue now demonstrably uses the legal AA interaction: the representative
candidate Nagafen run sends 87 backstab requests producing 123 native calls, 54 hits
and 4515 damage. It casts no ineffective stuns, spends 21.2% of time casting Greater,
retains 1121/3007 mana and leaves 18,457/32,000 boss HP at 300s. This is an actual sustained
damage/long-fight gap, not a missing combat packet. Rear-position component DPS
must not be substituted for solo frontal combat. Monk remains much stronger in
this controller; changing its established mechanics or adding broad multipliers
would be a separate balance decision.

Cazic remains lethal for the frontal Rogue cohort in both arms. Its candidate
Greater cohort median survival is 47.35s versus 94.25s before, with 64% median time
controlled and 97% mana remaining. Seed 1 spends 30.35 of 47.35s feared and casts just
one Greater. Stronger stats do not remove the need to prepare for control effects
and execute the encounter; no NPC or control mechanic was altered here.

Caster effectiveness is also encounter-dependent: Superior gains Nagafen wins
0/5→3/5 and retains Innoruuk5/5, while Cazic/Eye still yield no wins. A representative
Nagafen death spends59.5% of time casting and30s controlled, with1317mana remaining.
Stronger healing/SD does not guarantee casts complete under pressure. These
remaining findings should guide subsequent focused player QA, not speculative
formula or custom-content edits in this release.

## Augmented sustain stress

Twenty additional corrected-controller outcomes equip20 existing legal augments
on the same pre-boss W/P/M hosts against Nagafen. Fresh SELECT-only acquisition
evidence verifies the stock augments and Vox-derived healing route; Nagafen's own
rewards are excluded. Requested200/actually198AA is an intentional matched cohort,
not maximum AA or full-pool exhaustion.

Both arms win all10 encounters. Median kill time is34.05s→35.10s for either heal
choice. Three candidate Greater seeds cast no direct heal and retain5034mana;
their native effective HealDamage sustain is674–1691. This earned combination is
already very strong in the shipping baseline, and the candidate does not newly
trivialize its kill speed. Exact named Paladin/sympathetic proc preservation is
verified in the parent's channel controls: the encounter ledger often carries
spell65535 and cannot assign every heal to a named effect by itself.

## Evidence boundary

Final policy hash: `9671fe4ccc3829579d49609003ee9702e968183ba7962fa22422e40c23b7cd1a`.
Current shipping base: `cc1dfc09331f9fc91e18d9c73579c5a9bbf915bf7fb32bef77e36889d5d8920c`.
V2 full adapter hashes: before`d78c4d7698e66821eab1e45f593dab66324e9f92441eaed943ce5ec947883a0d`,
after`df3b65737de644a269de16dbc6cf9fe4dd1e486e2b962d974d707facf032da20`.

All raw results, input/output/binary hashes, failures and timeouts remain under
`E:/EQ_Local_Dev/artifacts/classic-balance-20261204/melee/`. `full/diagnose.py` records
damage channels, bossHP, cast occupancy, resources and observed healing. Combat
uses native client/NPC processing and a fixed arena/controller, not whole-room
assists, every quest script or human tactics. No player acceptance or deployment
is claimed by these tests. Gameplay deployment, wiki and installed knowledge
updates belong to the parent release record; diagnostic tools have no independent
player-facing behavior to publish.
