# Kunark Epic 1.0 QA • December 13, 2026

**Hold for fixes.** Tested the 934989846 candidate using a private MariaDB copy, native diagnostics and synthetic characters. Shared LocalDev and production remained on expansion 0, cap 50, with zero tasks in the epic range. No game deployment, tuning, client changes or public wiki update. The [player checklist](README.md) remains open.

## Original findings

[Follow-up testing](resurrection.md) corrected the scope of the third finding and verified the combined fixes. The original hold above applies to the tested revision.

1. All eight restricted click effects failed when the epic class was held outside the primary slot. The item equipped. Casting permission and the actual item-slot cast both returned false. In server-mods/code/zone/spells.cpp, Mob::CheckItemRaceClassDietyRestrictionsOnCast uses a single GetClass bit for type 5. Retest a narrow epic eligibility correction with all held slots, released classes, nonmembers and normal item restrictions.
2. Speed of the Shissar (1939) failed for a primary Enchanter targeting self at 60 on both 10650 and 810650. All 16 spell class fields and GetSpellMinimumLevel returned 255. Mob::CheckSpellLevelRestriction rejected the targeted buff with message 197. Test an item-specific level policy with low-level recipients and unrelated buffs protected.
3. The loaded-player constructor in server-mods/code/zone/corpse.cpp leaves the m_become_npc boolean without an initializer. The fresh player constructor sets it false. In the diagnostic constructor control, explicitly prefilled storage with bytes 0 versus 1, then constructed the same rezzable saved player corpse with an online owner. The NPC flag followed the prefill. Reviviscence (1524) sent the right resurrection request for zero and failed for one. This is a reproducible initialization defect. Its live frequency is unknown. Initialize deterministically and test loaded and new corpses through actual world acceptance.

## Completion

Eight migration checks returned zero. The isolated ruleset was expansion 1 with cap 60. No accounts, saved characters or inventory existed initially. Real Lua and Perl final-hand-in fixtures produced 17 distinct original identities. Recipe 9834 supplied the Warrior identity. The native diagnostic called the candidate grant and record methods with those identities and real task and inventory storage. The Paladin uses a separate summon and record path. In this diagnostic the isolated expansion rule stood in for the personal-era lookup.

All 16 task definitions passed two sequences, one with activity updates and one with deliveries. Fresh zone processes loaded accepted tasks, recorded completion and reloaded history. All rejected a repeat acceptance. Earthcaller first left Swiftwind active. The first claw left the second objective active. Two additional same-process tests persisted both Ranger and Beastlord items at slots 33 and 6011. Final counts were 34 completed histories and zero active tasks. The history driver does not reload inventory between awards. Only the same-process pair checks establish two persisted items.

The retained December 5 native balance build was extended for isolated QA with extracted December 13 reward methods, not a full candidate server. Script callbacks, recipe output and native delivery were separate stages. No claim of full quest walks, client packets, faction progression, physical combines, full cursor recovery, personal unlock persistence, raid scripting or player acceptance. The tests stopped at the world request boundary for resurrection. No release sign-off.

## Click and pet coverage

Both original and Ascended primary-class controls ran with no AAs. Druid, Shaman and Necromancer landed their effects on a Drolvarg sentry control. Against Venril, Wrath of Nature landed, Curse of the Spirits was resisted and Torment of Shadows met movement immunity. Hostile click probes advanced the casting client without running the victim AI to isolate spell resolution. Celestial Tranquility and Barrier of Force applied. Manifest Elements produced a level 50 pet. The Cleric and Enchanter exceptions are above.

42 separate 60-second pet-only attempts covered six primary owners with both reward tiers on three bosses. All 42 produced the expected spell, owner and class slot. Each received an attack order. Positive pet damage occurred in 36. Malignant Dead (442), Greater Conjuration Water (633), Manifest Elements (1936) and Spirit of Khati Sha (2631) each landed damage in 6/6. Frenzied Spirit (166), Invoke Death (443) and Kintaz's Animation (690) each recorded 4/6. The owner did not heal or attack. These runs check summoning and engagement, not sustained pet builds.

## Combat

[All-class measurements](kunark-combat.csv) include a second Warrior configuration. The combat harness loaded the native maps, spawns' positions and NPC AI. Checked 19 NPC fields, all three spell-list rows and five entries against LocalDev. Venril uses Deadly Lifetap (993), recorded 269 times in baseline event streams, with no active spell-list entries. The native harness tested single bosses without adds, scripts or raid resets.

| Boss | Zone | Original deaths | Ascended deaths | Prepared original deaths | Prepared Ascended deaths |
|---|---|---:|---:|---:|---:|
| Venril Sathir 102112 | Karnor's Castle | 51/51 | 51/51 | 17/17 | 17/17 |
| Trakanon 89154 | Old Sebilis | 50/51 | 48/51 | 17/17 | 17/17 |
| Talendor 91093 | Skyfire | 43/51 | 40/51 | 12/17 | 15/17 |

Zero kills in 408 owner encounters. All other outcomes were timeouts. Mode b used three seeds per pairing over 120 seconds. Mode prep used one further seed over 180 seconds after Fortitude, Shield of Words and Symbol of Naltron with all three present. Different duration and seed prevent attributing differences to buffs. Use the recorded survival time alongside DPS, which is averaged over time alive.

Each synthetic level-60 character spent 200 points through the retained diagnostic AA catalog. The base was Warrior/Cleric plus the reward class, with Wizard third for Warrior and Cleric. Pre-raid Ascended equipment, no augments, original versus dedicated rewards. Greater Healing and autoattacks, no specials, with Ice Comet on the Wizard profile. No class rankings or tuning conclusions. Repeat with earned Kunark raid equipment, optimized class rotations, owner-supported pets and curated current AA prerequisites after resolving clicks.

## Evidence

Private checkout artifacts/epics/kqa contains the isolated drivers, task and click traces, combat inputs and output under evidence. Recompute with analyze_kunark.py against that directory. The analyzer verifies paired inputs, native engagement, budgets, preparation buffs, deliveries, task reloads, pet ownership and the observed click failures. Review the assertions when fixing the defects. The three bosses used the same private item cache as the [preceding comparison](validation.md). The combat diagnostic hash was 6e9cde4e9843964f7e29ae44066ab82b8b04dab76a86af0220e2ed4814f00751. No player information belongs in the published wiki.
