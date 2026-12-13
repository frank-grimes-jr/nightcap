# Native skills and combat, levels 51–60

December 12, 2026 test candidate. Keep Classic and cap 50. No database writes,
client change, item cache work, spell edits, AA changes or custom quest edits.
The shared skill-cap implementation needs a matching common rebuild in consumers
including world and zone. Rebuild attack.cpp against the active paired server.
Do not install the isolated test objects. Rollback uses the preceding matched
binaries. No earned skill or character rewrite is part of this release.

## Findings and controls

LocalDev and production returned 58,359 identical rows for classes 1–16 and
skills 0–77 ordered by class_id, skill_id, level, cap. Tab-separated LF text
with trailing newline SHA256 49aea2313d3639713bc3272e22ff633ec926ac43898e863f5d0b39506c82fef5.
The [fixture](../../../tools/tests/fixtures/kunark_skill_caps.csv) projects first
row, first positive level through 60 (0 if absent) and caps at 50–60 by pair.
61 means no row through 60. Earlier values in the test are presence markers.
603 pairs, 599 with positive caps at some point in this range, 6,577 positive
entries. No decreasing tracks. The database values stay intact.

* The trainer previously returned the first row. 67 pairs had a zero before
  their first positive cap, and two more had only zeros through 60. Require
  a positive cap. Existing current-level, ownership, cost and seeding checks
  remain. This corrects early trainer metadata too, without giving free ranks.
* Class/skill maxima previously truncated a composite key to eight bits.
  A sparse reload reproduced Warrior and Shadow Knight Double Attack aliasing.
  Retain full keys, clear maxima on reload and clamp even the first record.
  This is a synthetic regression case. Neither current dataset had that gap.
* A Wizard primary with a held Warrior, Paladin, Ranger, Shadow Knight, Bard,
  Rogue or Berserker was still using the level 50 table. 140 mismatches across
  51–60 in the two extra slots. Use the native melee table and post-54 point
  in any slot. Preserve Monk priority, the established held Beastlord
  unarmed-only rule, nonplayer behavior and the level 50 controls.
* The Berserker Frenzy floor was primary-only at 51–60 (20 mismatches).
  Check held membership. Floor before criticals and additive damage is 40 at
  51 and 48 at 60. No modifier stacks per class. The equipped Frenzy base is
  still 23/25/26/27 at 50/51/55/60 under the fixture. Backstab at 100 percent
  retains 50/76/88/120 at 50/51/59/60, including the separate 140 percent check.
* With ClassicTripleAttack false, the conditional chance after a successful
  primary double attack is floor(100 × skill / (skill + 800)) without bonuses.
  At cap 50 this is 5 percent. A newly seeded skill of 1 rounds down to zero,
  but the skill-up attempt precedes the chance roll. No rate or rank tuning.

Run python -m unittest test_kunark_skills test_multiclass_skill_progression
test_multiclass_fists test_wpm_combat from tools/tests on the native Windows
host. Test the lifecycle and trainers with the corresponding repository
PowerShell tests. Fixtures exercise extracted source, not live encounter DPS.

## In-game test spike

1. On ordinary Classic, use the East Commonlands Ancient Chronicler and verify
   the cap stays 50 even after quest 9840. Check a guild trainer at the native
   unlock and one level early. No early purchase or loss of points. Check a
   level 50 Rogue and Berserker against the same eligible target.
2. Only in an isolated future unlocked environment, level single-class Paladin
   and Shadow Knight in Karnor's Castle from 55 to 56. Confirm Triple Attack
   begins at 1, caps at 10 and reaches a cap of 50 at 60. Verify advancement
   and relog. Repeat with these classes in slots two and three, then with a
   Warrior present to check the higher held cap wins.
3. Against the same nontrivial target in Sebilis, rotate Wizard, Berserker
   and Cleric. Match offense, skill, gear, buffs, haste and target mitigation.
   Compare noncritical Frenzy and regular hits at 50, 51, 54, 55, 56, 59, 60.
   Use server traces for intermediate floors. Repeat with Rogue Backstab and
   Monk fists. Remove the melee class and verify its benefits disappear.
4. Confirm all 16 classes against the fixture, including normally unavailable
   skills and specialization restrictions. No live QA or balance acceptance yet.

Wiki review covers combat, class progression, trainers, Features and Recent
changes. No active behavior, new command or catalog data is published. Retain
the existing review backlog. Update the public guides when deployed.
