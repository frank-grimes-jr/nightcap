# Private Kunark combat and cures · December 14, 2026

This private zone supersedes the prior raid-balance.md build. Boss rows, custom
definitions, Classic, AA ranks, specialization formulas and shared rules remain
unchanged. No shared branch promotion or public release.

## Rules

Use the existing version-zero raid list, current hate, global and personal
Kunark, levels 51–60, and up to five equipped upgrades from the 122 reviewed
families. Normal items do not count. For each qualifying piece the zone grants

- Five mana per tick total (previously three), before the existing regen ceiling.
- Three percent preservation for listed self heals and cures, five percent for
  listed offensive gems against the engaged raid NPC. This applies to default
  gem cost after the emergency Remedy discount and before normal focus and
  specialization. No change to healing amounts. Emergency Remedy at five
  pieces costs 114 before focus versus 134 previously.
- Four percent more damage for listed direct player casts and periodic ticks
  on the engaged raid NPC. The direct path uses the existing heroic cast
  eligibility check. Resists still apply. See Direct, Periodic and Support in
  common/kunark_sustain.h for the exact limited stock spell selection.
- Two melee damage modifier points versus the listed opponent. Applies to
  player melee and owned Vocaration elementals from spells 1671–1678.
  Excludes throwing and archery. The existing Defensive offset is independent.

With one or more pieces, self Counteract Disease or Counteract Poison can finish
a raid-source effect that would otherwise retain exactly one counter. No extra
counter carries over. This changes cure effectiveness, not vendor inventories
or who can learn a spell. Disease was exercised on Hoshkar. The poison branch
still needs an appropriate active raid effect in game.

## Native trials

[234 individual outcomes](combined.csv) span 13 plans, three seeds per plan
on six original dragons. Every build spent 200 AA including Stalwart Endurance
III. Level 60 Warrior / Cleric with a third class, Peak upgrades and Prismatic
augments, trained skills, one NPC, virtual clock and transport, 15 minutes.
All plans prioritize emergency Remedy under 35%, then Superior Healing and
Counteract Disease while Diseased Cloud is present. Evasive and emergency
Fortitude are available on discipline plans. Seed reuse and differing rotations
make aggregate rates descriptive. No full-zone or manual acceptance claim.

| Third class and rotation | Silverwing | Phara Dar | Xygoz | Druushk | Nexona | Hoshkar |
|---|---:|---:|---:|---:|---:|---:|
| Monk, Mend and melee specials | 3 | 2 | 2 | 3 | 2 | 3 |
| Necromancer, Splurt and Deflux | 3 | 3 | 2 | 3 | 3 | 3 |
| Wizard, Lure of Lightning | 3 | 3 | 0 | 2 | 0 | 3 |
| Druid, Winged Death and Starfire | 3 | 2 | 0 | 2 | 0 | 3 |
| Magician, water pet, Malosi and Scars of Sigil | 3 | 1 | 2 | 3 | 0 | 3 |
| Enchanter, Tashanian and Anarchy | 3 | 1 | 0 | 2 | 0 | 3 |
| Shaman, Bane of Nife and Blizzard Blast | 3 | 0 | 0 | 0 | 0 | 0 |
| Druid, Winged Death and Wildfire | 3 | 0 | 0 | 2 | 0 | 2 |
| Magician, water pet, Malosi and Shock of Steel | 3 | 1 | 1 | 0 | 0 | 1 |
| Enchanter, Tashanian and Dementia | 3 | 0 | 0 | 3 | 0 | 3 |
| Shaman, Malo and Ice Strike | 2 | 0 | 0 | 0 | 0 | 2 |
| Shaman, Turgur’s Insects and Ice Strike | 3 | 0 | 0 | 2 | 0 | 2 |
| Enchanter, Forlorn Deeds and Anarchy | 3 | 0 | 2 | 2 | 0 | 3 |

The first seven plans use 65% healing and 2,100 mana reserved against offensive
casts on Xygoz and Nexona, 1,200 elsewhere. Monk uses 55% with Mend below 75%
and disciplines only on Xygoz and Nexona. The next four use 60% and 3,000/1,800.
The final two use 55% and 1,600. Secondary spells retry after 18 seconds if
absent. Slow attempts do not establish successful slow application. The driver
uses original costs for routine spells and the discounted threshold for emergency
Remedy. Magician summons Greater Vocaration Water with a reagent before combat.
Pet contribution is non-player source damage in the single-NPC ledger. No
resummons, complete spellbook search, or claim of globally optimal rotations.

120 kills, 101 deaths, 13 timeouts. All timeouts were Phara Dar. Nexona and
Xygoz remain the main gates. Prioritize more seeds and Shaman sustain before
more power. Compare Necromancer tap healing against spell cost before promotion.
A Nexona seed-one Wizard trace showed Lure damage 3,545 to 4,254, modal debit
301 to 227, Superior debit 163 to 140 and regen ticks 27 to 37. This is a
mechanics spot check against the earlier caster study, not a paired win-rate
comparison. One Phara Dar death had 200 HP in the final sample. The final
Winged Death tick requested 513 against 299 remaining at the terminal time.
The checker requires lethal ledger evidence for such a discrepancy.

## Verification and rollback

The fixture tools/tests/fixtures/kunark_sustain.cpp and existing check_sustain.py
and check_combat.py passed. Prior and new classic-gear and locked-credit traces
matched. The ignored artifacts/realm/balance/combined/combotrials.tar.gz includes
inputs, raw traces, adapters and trial drivers. Extract and run
python check_combined.py combinedruns altcombo slowcombo to reproduce combined.csv.
Keep test executables out of the game tree.

Private zone SHA-256 989fc70866f5649b562eaaf292b58bf97f2a8df13421d7eafb579143114f94a0.
Build zone only. Existing world, cache and client remain paired. To roll back
with the private realm empty, stop the private supervisor, restore its saved
/tmp/pre-combined-1214-zone (165fefa4c009) and relaunch. Verify hashes, encounter
data, Virella login and camp. No database rollback needed.

Manual QA remains open. Repeat those rotations on all six original VP bosses,
including pets, movement, resets and ordinary adds. Confirm cure counters, costs
at low mana, periodics, credited versus locked characters and zero versus five
pieces. Confirm buffs and costs normalize after aggro clears. Wiki review found
no public player impact from the private build. Existing refresh drift is pending.

The private supervisor restarted with unchanged item and spell caches. Virella entered VP and camped. Both shared targets verified at expansion 0 and level 50. Only private QA was at expansion 1 and level 60.
