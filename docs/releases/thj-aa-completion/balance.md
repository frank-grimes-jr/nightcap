# Classic encounter rehearsal

The largest measured change in the level-50 Warrior/Cleric/Wizard control was 1,505 additional damage from one Volatile Mana Blaze. With Warlord's Tenacity active, the same character retained 202 more HP on average after 24 seconds of Lord Nagafen's melee pressure. This comparison used Ascended gear, 47 points in the previous policy and 101 points in the candidate, including all prerequisites. The exercise isolates the power purchased by those additional points. It does not establish whether this is the best use of the points.

## Progression and combined effects

Each row compares the same character, gear, NPC and 32 seeds. The reference character bought the strongest previously available ranks within the selected lines and progression step. The candidate bought the two indicated ranks. Point figures include prerequisites. HP is the mean at 24 seconds and damage is the landed Blaze at one second.

| WAR/CLR/WIZ gear | Candidate Blaze / Tenacity rank | Spent before → candidate | Damage before → candidate | Ending HP before → candidate | Ending mana both |
|---|---:|---:|---:|---:|---:|
| Base | 0 / 0 | 0 → 0 | 0 → 0 | 1,329 → 1,329 | 2,662 |
| Polished | 1 / 1 | 47 → 50 | 5,300 → 5,300 | 2,003 → 2,077 | 1,989 |
| Exalted | 2 / 3 | 47 → 74 | 6,248 → 6,872 | 2,611 → 2,827 | 2,345 |
| Ascended | 3 / 6 | 47 → 101 | 7,528 → 9,033 | 3,935 → 4,136 | 2,825 |

The Ascended cast spent 1,882 of 4,707 mana in both cases. Its 9,033 damage is 28.2% of this level-55 Nagafen control's 32,000 HP, up from 23.5%. That result assumes one landed cast. It leaves substantial room for other held classes to concentrate damage in the same opening. Repeated Blaze use is subject to the native family reuse and target immunity.

A separate Warrior/Cleric/Monk control used Tenacity alone. At Polished, Exalted and Ascended quality it increased average ending HP by 74, 215 and 203, respectively. The rank-six ability offered 1,136 base healing, 1,000 temporary max HP and a 136-HP periodic debt. In this bounded exercise, effective healing averaged 611 before three debt ticks. The simulator used the original HP ceiling in both arms and omitted increased healing headroom. All tested profiles survived the short window.

A Ranger/Rogue/Cleric control landed a single qualifying Headshot on an ordinary 1,000-HP humanoid of equal level. The prior policy supplied zero AA damage. Rank 1 at level 10 added 5 damage for 7 total AA points, rank 3 at level 35 added 60 for 17 points, and rank 7 at level 50 added 80 for 37 points. Each matched rare target and raid target received zero additional damage. Matching target and player levels tests this protection independently of the over-level gate. These are per-proc amounts. Encounter proc rates depend on eligible attacks and equipment.

## Measurement and acceptance

The class-mask audit also makes pet, focus and melee lines reachable by additional single-class characters. Verify Druid suspend/zone/recall with a legal summoned pet and contrast it with a charmed animal. For Bard pet affinity and expanded item proc lines, compare the same instrument or weapon and the same eligible pet over matched pulls. For Beastlord Twincast and caster Twinproc, record qualifying parent spells, procs and secondary triggers separately. Verify multi-class access to Combat Fury and Veteran's Wrath cannot add bonus stacks from multiple archived identities. These class-specific interactions require player measurement beyond the controlled encounters here.

The rehearsal ran 384 paired windows, 768 simulations in total, plus nine conditional Headshot controls. It combines the repository's seeded encounter runner and the historical native level-50 gear measurements with the candidate's compiled damage, mana, Tenacity and execute formulas. It checks available ranks and prices against the retained before and candidate policies. Fixed gear holds the comparison steady. Gear tiers and rank pairings are sample progression steps. [Rehearsal](rehearse_balance.py) · [Raw output](balance-results.json) · [Measured character stats](../../balance/native-equipped-stats.json) · [Nagafen melee control](../../../tools/balance/fixtures/nagafen-melee-control.json)

The 24-second pressure control includes Nagafen's captured melee profile. It excludes his fear, spell AI and movement, player attacks outside the measured AA, pet damage, defensive skills, other buffs, healing focus, full post-Tenacity debt, recovery between pulls and mana sustainability over multiple encounters. Each paired arm scheduled the same actions to preserve identical random draws. Both groups received three periodic ticks, with zero magnitude in the arm lacking Tenacity. The separate 2026-09 native zone harness predates this candidate's content and binary.

Run `python docs/releases/thj-aa-completion/rehearse_balance.py` from the feature checkout to reproduce the raw output. On an isolated test server, repeat the level-50 comparison in Nagafen's Lair with real equipment, target immunity, the native cooldown, the full Tenacity duration, player healing and an ordinary same-level humanoid control. Include cleric proc heals, Mortal Coil, pet sustain, heroic stats, augments, range, movement, encounter mechanics, and repeated pulls. Record AA costs, crit/resist counts, time to kill, net healing, HP and mana remaining and cooldowns before accepting the balance. Candidate player combat and owner balance acceptance remain pending.
