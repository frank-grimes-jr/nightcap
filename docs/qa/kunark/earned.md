# Earned Kunark rewards · December 14, 2026

Installed on the private QA realm only, following [progression](progression.md).
The shared realms still report expansion 0 and both caps 50. No public wiki or
client update is needed for this isolated build. The prior searchable audit
describes the baseline. Use artifacts/realm/rewards/installed/Kunark-gear.html
for the updated direct-drop catalog and [earned.csv](earned.csv) for stat floors.

## Design and scope

All 24 Dreadscale, Trooper Scale and Scaled Mystic completions guarantee
Ascended gear. The eight-piece totals below are raw item sums, without a
second bracer, augments, buffs or caps.

| Set | HP | Mana | Healing | Spell damage | ATK |
|---|---:|---:|---:|---:|---:|
| Dreadscale | 340 | 205 | 0 | 65 | 15 |
| Trooper Scale | 380 | 0 | 10 | 10 | 45 |
| Scaled Mystic | 260 | 340 | 60 | 35 | 0 |

The other guaranteed Ascended completions are Veltar’s shackle, Rile’s final
cudgel, Telcha’s Regal Band and the Queen’s Spirit Wracked Cord. Direct Cord
loot stays random. Return-only scripts preserve the quality of a single submitted
band or shackle. Keep Normal 5128 as an input for Greenmist recipe 9814.
Its output 5127 retains the original identity and receives improved stats.
The four tiers use 40/60/80/100 percent of each floor rounded to five.
Preserve stronger values, ratios, ordinary stats, clicks, augments and effects.
Keep Doval’s existing +440 Residents reward pending repeatability testing.

Added a local pauldron route using existing note, reference and Banded Mantle
IDs. Its requirements are a Nightcap design based on the vambrace quest.
The independent 2% Crescent Wrist Wraps roll on Kly believers preserves prior
loot pools. Only 120 listed Kunark goblins move from NPC faction row 673 to
9632. They keep primary faction 259 and its -5 hit. Brood 451 gains rise from
1 to 5. Telcha gives 15 each to Brood and Sarnak Collective for a skin or pair
of salts. Her +500 completion bonus stays. Warmly 750 and Ally 1100 remain.
At -800, 310 eligible kills reach Warmly before modifiers or turn-ins.

## Installation and evidence

Use only internal nc-krealm-private and the synthetic QA database, after the
prior gear, original Peak and progression releases. Verify the hostname against
Docker and stop the private supervisor with no users connected. Keep the
preimages of all 276 item rows, faction and loot relationships and 14 scripts.
Run earned_quests.build(Path(...)) over the stock quest root, checking every
file against earned_sources.json. Write the returned bytes at the same relative
paths. Run earned.py output in one MariaDB session with @kunark_qa_host set
to the independently verified hostname. It rejects a second install. Pair
scripts and SQL before starting the private supervisor to rebuild shared memory.
No native changes. Run the two tools/tests/kunark_earned tests with Perl and Lua
and the quest root as argument. For immediate rollback verify no drift, stop QA,
restore artifacts/realm/rewards/quests-before.tar to the quest root and run
restore.sql with the same guard. Rebuild the cache. Reconcile earned inventory
and character faction separately after play.

Forward and reverse SQL rehearsed together, duplicate and host guards tested.
90 Perl checks and two Lua paths passed against the installed scripts with
simulated trades. Non-GM Karnella entered Firiona Vie and camped. Five report
tests passed. From the checkout run python docs/qa/kunark/check_earned.py
artifacts/realm/progression artifacts/realm/rewards/installed. The 6,160 Classic
definitions matched. All 4,005 direct Kunark definitions checked. Only three
Kly believer routes added. Of 276 targeted definitions 271 improved, including
217 HP, 132 mana, 114 ATK, 85 Healing Amount and 81 Spell Damage increases.

## Connected QA pending

1. Give Klok Foob in Lake of Ill Omen one then two Catfish Croak Sandwiches.
   Expect no award for one, then Foobscale Coif. Check all declined items return.
2. Ask Xlixinar Arcut in Overthere about pauldrons. Take note 14795 to Prime
   Hierophant Vek in East Cabilis with Pit Fighter Dob’s Diseased Tongue,
   Sapphire and Opal. Return reference 14787 with a Banded Mantle for 604978.
   Check the existing vambrace path separately. Test Dreadscale with Sarth and
   Sirtha, Scaled Mystic with Shezlie and Zazlan, and Trooper with Drixiv.
3. Check Dalnir Kly believers, Kaesora, City of Mist, Droga, Nurga and Chardok
   drops against the catalog. Compare goblin hits with non-goblin controls.
4. At level 50 Warmly obtain the signet. Follow the traitor, spy and shady
   goblin steps. In Droga give report 6474 to the angry goblin. Follow grid 134
   to waypoint 11. Return Skargus’s head and signet to Telcha. At Ally give
   the Queen the band, urn and sinew. Expect the same band quality plus 605723.
5. Complete Veltar and Rile, test shackle returns at Marthor and Gandan, and
   verify the Greenmist combine. Epic completion and combat QA remain paused.
