# Epic 1.0 candidate • December 13, 2026

## Private integration follow-up · December 16

[Release rehearsal](../../qa/kunark/rehearsal.md) supersedes the older
connected coverage. All class trackers accepted, 17 exchanges passed
and the Master of Elements recorded the Magician completion. Only
actual quest grants advance the tracker. Legacy exchange remains
separate. A saved color of zero no longer causes a false transfer
quarantine for eligible Kunark originals with matching default colors.
Owner acceptance and the remaining connected class routes are open.


## December 13, 2026 · Epic test branch and resurrection replies

The first three epic fixes reached Git test at a11657b7e. [Response QA](resurrection.md#response-qa) found two more issues. The follow-up preserves integer XP and ignores stale replies before completion. This affects all percentage resurrections. Classic stays locked at level 50 on both shared targets. No runtime deployment or connected acceptance.

[Combined epic QA](resurrection.md) passed all three reported blocker checks in isolation. Corpse flags now default to false on direct construction. The database loader already restored them correctly. No shared unlock or deployment. Connected player acceptance remains open.

Git test candidate. [All-class validation](validation.md). No test or production installation, global unlock or client release. [Decision](../../adr/0084-kunark-epics.md).

## Player behavior to verify

Hail the Epic Forgemaster in East Commonlands. Select the offered track phrase before doing the final turn-in. One nonrepeatable quest per class records the final reward, with independent objectives for the Ranger blades and Beastlord claws. No retroactive credit or extra task payout. This is a completion journal, not step-by-step tracking of the original dialogue. Verify both orderings for Ranger. Both objectives should be active from acceptance for Ranger and Beastlord. Accept a tracker, camp and reconnect before finishing. Verify quest history after a second reconnect.

The original quest now gives the Ascended reward directly. Both Forgemasters return trade-window items and coins. Use the exact offered ascend phrase with a single matching original in a top-level pack slot. No payment. No exchange of a summoned Orb or unrelated Fire staff. The normal Warrior blades can be rejoined before exchange. Test a missing item, bank-only copy, equipped copy, duplicate, incompatible socket, customized instance, lore conflict, combat, relog and retry. Confirm instance GUID, charges, binding, color, ornaments and compatible augments survive. Existing Paladin grip and legacy phrase remain. A refused or uncertain database write requires inventory verification before any retry.

All classes need a primary and a secondary or tertiary test. Use an isolated released-era copy with personal Classic, eligible Kunark and released-class characters. Verify the locked cases cannot earn new non-Paladin rewards. Confirm wrong items are returned. Check all NPC paths in the actual zone and version, including global/ID script precedence. Inspect effects, item links, lore and quest window. Compare melee, healing, spells, pets and sustain on the same legal character before and after equipping each reward.

| Class | Completion QA | Expected ID |
|---|---|---|
| Warrior | Kargek Redblade in East Freeport. Four original components in the Red Scabbard. Test manual and automatic combines with 20667, 20670, 20671 and 20672 in 17859, split and rejoin without repeat credit. | 810908, split 810909 and 810910 |
| Cleric | Avatar of Water in Timorous Deep. Check resurrection. | 805532 |
| Paladin | Irak Altil in Fear. Check Avenger tiers, grips and free original exchange. | 810099 |
| Ranger | Faelin in Burning Wood and Xanuusus in North Karana. | 820487 and 820488 |
| Shadow Knight | Marl Kastane in City of Mist after Lhranc. Verify faction refusals. | 814383 |
| Druid | Xanuusus in North Karana. Check three spirits and scimitar. | 820490 |
| Monk | Both Kaiarens in Trakanon's Teeth. Reject level 45 or wrong class before hand-in. | 810652 |
| Bard | Baldric Slezaf in Dreadlands. Check instrument effects. | 820542 |
| Rogue | East Karana or Kithicor to Highpass Hold. Anson 407060 is a 50% spawn. Summon Stanos. | 811057 |
| Shaman | Correct Spirit Sentinel 94141 in Emerald Jungle. Check faction and XP. | 810651 |
| Necromancer | Kazen Fecae in Lake Rathe. Deliver Gkzzallk. | 820544 |
| Wizard | Solomen in Temple of Solusek Ro. Include surplus test. | 814341 |
| Magician | Bimble in East Commonlands must lack 19436 after boot and restock. Existing scribed spell still works. Master of Elements in Sky awards the scroll plus the dedicated Orb. | 828034 |
| Enchanter | Sarnak imitator in Burning Wood. Hand in bundle 10639. | 810650 |
| Beastlord | Dumul near Scout Vyrak in Emerald Jungle until Luclin. Also test Shar Vahl later. | 808495 and 808496 |
| Berserker | Keras in Lake of Ill Omen, level 46+. Test every medal and the Goblinmaster. | 868299 |

The four-element hand-in is required for the Ascended Orb. The server filters five stock merchant lists on both loading paths, preserving stored stock and spellbooks. The ordinary summon remains 28034. No changes to AA ranks, personal release credentials, the Last Lantern or previously issued items.

## Temporary access and balance

- Dumul uses the existing NPC type in a separate version-zero placement for eras 1 and 2. Test location, visibility, faction and navigation in game. Start with the Copper Medal from King Tranix. Complete all six spirits including the Watcher via Dumul. Scout Janomin becomes eligible at Kunark. Retain Sihmoj's trial in Timorous Deep. Return to Dumul for the historian, collection and hunt stages. Use the original containers and ingredients. Verify the Draz encounter, returned seal, final chest and both claws. Check that stock Luclin routes take over at era 3.
- For Berserker verify Treanik in Dagnor's Cauldron, Praklion at night and the 30% HP event, the Fear imp and the four reagents. Retain the original philter recipe. Test the Dreadlands paw source in Kunark and stock Stonebrunt at Velious. Test the Emerald Jungle gland until Luclin. At the Lurking Hopeful show the medal and retrieve it before paying the existing 1,000 platinum alone. Test another character, failed spawn, wrong coins, overpayment and cooldown.
- [Exact bonus drop tuples and chances](../../../server-mods/code/common/kunark_epics.h) restrict additions to fresh public spawns. The BST ore, gems and padding come from specific black reaver, warlord and froglok king spawns. Verify no instance, resumed spawn or other shared loot table receives them.
- Existing dedicated profiles stay intact. Six new IDs copy the corresponding ordinary Ascended appearance, class, effects and sockets and use dedicated epic damage near 1.35 times base. The split blades are 19/24, claws 18/22, Orb 27/30 and axe 62/37. The axe and offhand claw keep 40 haste. Review the two-claw combined stats and Twin Grip interactions in play. These are candidate values. See the controlled combat results below. Owner acceptance remains open.

## Integration and recovery

1. Compare [raw quest preimages](preimages.json) again, check ID/name dispatch, preserve concurrent custom changes. Null means no existing file. Confirm the current native release lineage, active era and classes. Do not install the full dev overlay over production.
2. Rehearse [the one-time SQL](../../../server-mods/sql/2026-12-13-kunark-epics.sql) on a disposable clone. Require a closed game, verified backup, reserved IDs and compatible tables. The script rejects replay and allocation conflicts. Run [verify.sql](verify.sql) and require eight zeros. Confirm inactive Classic spawns and era boundaries separately.
3. Pair zone, Perl and Lua bindings, all 26 quest files, the SQL migration and rebuilt shared item cache. Use the matching world and shared_memory build and supported whole game restart. No launcher files changed. Keep Kunark disabled on shared environments. Test with the current signed RoF2 client in isolation.
4. Before reopening, recovery restores the paired prior artifacts and exact pre-window content on the closed clone. After play reconcile new IDs, task history and character progress first. Never restore a stale player snapshot, replay hand-ins or assume both deliveries are atomic. Stock multi-item delivery and native inventory publication still need failure and full-cursor QA.
5. Wiki review required at release for Epic Forgemaster, Magician spell source, class rewards, tasks, effects, zone pages, Features and Recent changes. No public update now because the behavior is candidate-only.

## Automated evidence

Compared 26 quest paths on both hosts, including absence of the new field script. The six changed translation units compiled separately against the retained Linux builder source. No linked game boot or player session. The isolated MariaDB rehearsal used public rows and schema-only character tables. Occupied task and repeat install failed closed. An injected spawn mismatch reverted the earlier update. Six new definitions, 16 journals, 18 objectives and eight split/rejoin recipe rows passed the read-only checks.

Run from checkout root with tools and tools/tests on PYTHONPATH and lupa.lua51 available. The combined Python run passed 63 tests. The Perl and Lua runs use isolated quest fixtures.

```
python -m unittest test_kunark_epic_resurrection test_kunark_epic_clicks test_kunark_epics test_paladin_progression test_paladin_weapon_grip test_paladin_grip_preflight test_paladin_quest_rewards test_kunark_classes test_kunark_skills test_personal_era_tasks test_tradeskill_auto test_tradeskill_stacks test_client_merchant_ui
prove tools/tests/kunark_epics.t
perl tools/tests/paladin_epic_quests.t ./server-mods/quests/ecommons/Epic_Forgemaster.pl ./server-mods/quests/poknowledge/Epic_Forgemaster.pl
lua5.1 tools/tests/kunark_epics.lua
```

Private rehearsal evidence remains under artifacts/epics in the kunark-catalog-20261212 checkout. See finalbuild.log, green.log, scripts.log and rehearse.log.
