# Twin Grip playtest

Starting at level 1, a character with Berserker in any held class slot can purchase Twin Grip for 9 AA points. The rank enables a two-handed slashing, blunt or piercing weapon in each hand. Each must qualify for Primary under the character's equipment rules. Both weapons keep their item types, delay, augments and instance identity.

## Backstab button candidate

On December 12 the owner reported a silent Backstab hotbutton with two equipped swords. A read-only check confirmed a level 10 Berserker / Paladin / Rogue with Backstab 1, Twin Grip, Chaotic Stab and Seized Opportunity. The saved button was skill 8. A level 10 Rogue cap of 75 allows the skill. The server already accepted both swords when a packet arrived.

RoF2 checks the primary class again during submission and later compares the primary weapon with a one-handed piercer. The paired client uses a current Rogue identity and trained skill at the combat check. With Twin Grip it sends the hotbutton through the stock special-attack submitter. Only the Backstab type check recognizes two equipped melee two-handers. It changes no item data. The zone checks ownership, both weapons, target, range and shared reuse. The earlier packet tests started after these client checks.

| Weapon | Candidate Backstab base and minimum |
| --- | ---: |
| Legal one-handed piercer | 125% |
| Twin Grip two-handed piercer | 140% |
| Twin Grip two-handed slashing or blunt | 75% |

The stronger eligible hand wins after weighting. A single two-hander still fails. At skill 200, a 13-damage two-handed piercer now beats a 24-damage sword by one base point (109 versus 108) in either order. The two percentages never stack. Ordinary attacks and explicit spell damage are unchanged.

### Installation and player checks

The [unsigned client and zone](backstab-build.json) are staged under `E:/EQ_Local_Dev/artifacts/berrog-backstab-20261212/`. The QA build reproduced the observed production zone and its original combat object, then replaced only `special_attacks.cpp`. Dependency checks and startup without configuration passed. Recheck the live predecessor before promotion. Publish the new DLL, 132-site catalog and description row 50016 together in a signed game update and install the matching zone during maintenance. No new SQL, AA purchase, world rebuild or cache refresh is required. Keep the previous pair available for recovery. Use a higher signed generation for client corrections.

1. On an isolated server with the paired build, fully restart RoF2. At level 10 hold Berserker, Paladin and Rogue. Train Backstab and Twin Grip. Equip Ascended Vox's Rimecleaver (960319) and Earthshaker (Ascended, 605667). Keep Frenzy, Bash and Kick idle until the shared combat timer is ready. Use the normal Backstab button behind an orc centurion in East Commonlands. Expect one attempt, hit or miss, and one cooldown. Pressing again immediately should give no extra attack. Repeat after swapping hands and zoning.
2. From the front, compare Chaotic Stab with a successful Seized Opportunity roll. In the unaugmented skill-1 fixture Earthshaker wins. A full strike submits 112 base and the minimum-only strike uses 7. Live mitigation, criticals and misses vary. Repeat with two mauls, then one lance in each hand position. Use the Lower Guk and Lady Vox controls below to measure burst and sustain.
3. Remove the second weapon, refund Twin Grip, release Rogue and change characters in separate controls. No unauthorized two-handed Backstab should fire. Verify a trained Rogue with a normal one-handed piercer still works and that Frenzy retains its existing cooldown behavior.

The pinned-client fixture reproduced the failed button before the fix. It exercises the installed calls with controlled game objects and a submission boundary. All nine pairs passed. The native server fixture independently covers the packet through hit submission. These checks do not establish in-game acceptance.

- Run `eq-client-dll/tests/run-equipment-native-tests.bat PATH_TO_EQGAME` for the 254 native checks, including the new [button tests](../../../eq-client-dll/tests/twin-grip-backstab.h). The 11 runtime tests, all 132 client signatures and the launcher’s real DLL and catalog pairing test passed. The launcher rejected the old catalog with the new DLL.
- Run `python -B docs/combat/thj-backstab/measure.py --output OUTPUT_JSON` for the 78 [combat cases](backstab-controls.json). The 21 combat reuse tests and eight class refresh checks also passed.
- The Combat, Features and Recent changes wiki sources describe the candidate. The 625-page build, search tests and seven equipment tests passed. No changes to commands, home, equipment rules or numeric catalogs are needed. The historical October 24 wiki review backlog and publication remain open.

## Direct equipment in production · December 6

Equip a two-handed melee weapon in Primary. Pick up another eligible two-hander from any inventory slot or bag and place it in Secondary. Replace either hand by dropping a different eligible two-hander on it. Pick up Secondary to put it away. If you pick up Primary first, the remaining weapon moves to Primary. Put the offhand away before equipping a shield or a one-hander, changing a Paladin epic grip or using a bandolier.

Fully exit EQ and press **Play** to install signed game release 2026120602. The original out-of-combat command remains optional. Both weapons retain their two-handed combat types. No repurchase or SQL migration is needed. [December 6 verification](../../releases/berserker-twin-grip/direct/README.md)

The client requests equipment eligibility during its normal class refresh. The server sends an identity-scoped update after the purchase commits, on a new class snapshot and when the effective rank is lost. Class membership alone is insufficient. The server checks the final pair even when the client submits an inventory move directly. The matching zone and signed client are live. Player acceptance remains open.

### December 6 direct-equipment baseline

The earlier inventory release artifacts are under `E:/EQ_Local_Dev/artifacts/twin-grip-native/`. The existing launcher reads the signed catalog. Keep the proxy, catalog, text and zone paired. Use the [release recovery notes](../../releases/berserker-twin-grip/direct/README.md) if a problem appears after reopening.

| File | SHA-256 |
| --- | --- |
| `server-build/v3/zone` | `e2fb73af4ffc887ec678a91a417c1ce3d4c6026180c97840a0f69e74517b9f14` |
| `client/dinput8.dll` | `f0e580377e0b49c707dc924a6b34fdcbf7aac9e9b7d0106ec8197031dc429ab5` |
| `client/dbstr_us.txt` | `2c44c6dd51c41a22824a58eac73229e5cd09d9d27a84b015722d44017789888c` |
| `client/catalog.json` | `2eca8cc91d5eb8b3a22ac55a63e6b5d89d22b7afc2991aa9324b959ee60056c1` |

The targeted build reproduced the shipped zone, rebuilt the changed units and the Client constructor, and checked existing field offsets, dependencies and seven linked symbols. See `server-build/v3/verification.json`. A separate clean rebuild stopped at 33 of 304 steps to limit memory use. The startup check reached the expected missing-configuration exit before connecting to a database.

The RoF2 tests passed 192 equipment checks, 4,096 class combinations and 131 client signatures. Launcher preflight accepted the paired proxy and rejected the old catalog pairing. Server tests covered hand selection, auto-equip and 27 MariaDB persistence checks, including rollback and queued items. A populated bag in the cursor queue blocks moves that would shift its contents into overlapping saved slots. Clear the queue and repeat the drag.

The repository updates Equipment, Commands, Multiclass, Features and Recent changes. Home, Combat and the item and zone catalogs need no changes. The wiki build and search checks passed. Nine of 36 wiki tests were skipped. Historical source review since October 24 and public publication remain open.

## Automatic Dual Wield in production

The initial December 6 inventory release allowed attacks with the pair but rolled the offhand against trained skill plus level. It requested a two-handed primary animation. The owner reported both weapons moving as one. With zero training, a level 2 character previously got only two successful rolls in 375 opportunities before bonuses.

A valid pair now automatically uses the greater of the character’s effective Dual Wield and the Monk cap for the current level. The server reads the existing cap table on every offhand check. This requires no trainer, Monk class, repurchase or permanent skill write. Removing the pair, refunding the AA or losing Berserker removes the benefit. Ordinary one-handed eligibility and skill training remain unchanged.

Each weapon keeps its own timer and two-handed combat skill. The server requests a one-arm swing or thrust for Primary and the usual offhand animation for Secondary. Simultaneous swings still share the normal animation throttle. Verify attack messages as well as the model. A successful offhand roll starts a round that can still miss.

| Level | Monk cap | Successful rolls out of 375 | Chance | Mean interval at delay 50 |
| --- | ---: | ---: | ---: | ---: |
| 1 | 12 | 13 | 3.47% | 144.2 s |
| 2 | 19 | 21 | 5.60% | 89.3 s |
| 10 | 75 | 85 | 22.67% | 22.1 s |
| 20 | 145 | 165 | 44.00% | 11.4 s |
| 50 | 252 | 302 | 80.53% | 6.2 s |

These are expectations with no haste, higher skill or modifiers. Ambidexterity and percentage bonuses still apply once. The native fixture exercises every roll at levels 1–50 and all nine weapon type pairs. The 50 fixture caps match the December 6 live table. The compiled controls also cover held classes, higher skill, removal, equal delays, ordinary one-handed combat, Paladin grips and saved inventory. See [build verification](dual-wield-build.json). In-game animation and encounter balance are pending.

[Production verification](../../releases/berserker-twin-grip/dual-wield/README.md) covers the updated zone and signed game release 2026120602. Only AA description 50016 changed on the client. The direct-equipment DLL, patch catalog and existing rank remain compatible. For future text generation, use the signed 2026120601 predecessor as input to the AA text generator.

### Player checks for this change

1. In East Commonlands use a level 2 Berserker with Twin Grip, zero saved Dual Wield, a delay-45 two-handed primary and a delay-50 two-handed secondary. Fight giant rats or decaying skeletons. Use a slasher and a blunt weapon to distinguish the attack messages. Swap hands and repeat. Check the one-arm primary swing and separate offhand animation. Several short fights may pass without an offhand round.
2. Repeat at level 50 against a sand giant in South Ro, first with unequal delays and then equal delays. Compare the approximate offhand round rate over many timer expirations. Count misses and separate double attacks from new rounds. Verify a two-handed piercer still trains two-handed piercing.
3. Remove Secondary and confirm the standard two-handed animation returns. Zone and relog with a pair. Refund the AA on a disposable character and check that saved Dual Wield matches the held classes and no extra one-handed access remains.

## What to measure

With Paladin held, compare Knight's Advantage at the same rank before and after equipping the pair. The server applies the normal double-attack bonus once. The knight-only restriction on one-handed double attacks already exempts a character who also holds Berserker or Rogue. The ordinary primary damage bonus and extra two-handed primary swings stay on that hand. Check Sinister Strikes separately for the offhand damage bonus, and Slay Undead on an undead target. Record healing procs as well as damage when comparing the pair with a shield loadout.

With Rogue held, either weapon in a legal pair qualifies for Backstab, including two-handed swords and mauls. In the candidate, one-handed piercers use 125% and two-handed piercers use 140% of ordinary Backstab base damage. Twin Grip slashing and blunt weapons use 75%. The bonus applies to ordinary legal one-handed piercers too. When comparing hands, the server includes the weapon-type modifier and picks one eligible weapon per strike and resolves its own damage, target immunities, skill and frontal effects. In the native packet-to-hit test, a Mithril Two-Handed Sword (21/40) paired with a Blackened Alloy Bastard Sword (24/39) produced **108 base damage** at Backstab skill 200. Swapping hands selected the Blackened Alloy sword again. The Ascended pair (42/40 and 48/39) selected the same sword family and produced **216 base damage** in either order. The lone Mithril sword produced zero Backstabs at either tier. With the same skill, a 24-damage Lunar Lance submitted **201** and a 24-damage maul submitted **108**. A 16-damage piercer (134 base) beat the 24-damage sword (108) in either hand order. These are submitted base amounts before mitigation and crits. At level 50, the minimum-only frontal hit was **70** for the lance and **37** for the sword or maul. Compare ordinary rear Backstab, minimum frontal damage from Chaotic Stab and full frontal hits with Seized Opportunity. The rank itself grants neither the skill nor its frontal effects.

## In-game QA

Use level 1 characters for purchase and equip checks, then matched level 50 characters for the encounter comparisons. Record primary and held classes, actual AA ranks and points spent, weapon IDs and delays, skill values, haste, buffs and augments. Keep the main hand constant between solo and paired pulls.

1. In East Commonlands, open the AA window. At level 1, check the AA as a primary, secondary or tertiary Berserker. Attempt the purchase with 8 points, then buy it once with 9. Confirm the wallet drops to zero. A character without Berserker cannot purchase it. Try a direct drag into Secondary before training. Buy the AA and repeat immediately with two level-appropriate weapons and zero Dual Wield skill. Leave the first general slot occupied by an unrelated item. A weapon requiring level 2 must still be refused at level 1.
2. Use a Mithril Two-Handed Sword (5401) in Primary and a Blackened Alloy Bastard Sword (3616) inside a bag. Drag the second sword into Secondary, lift it and put it back. Replace each weapon using a third eligible weapon, checking the displaced item on the cursor. Lift Primary and verify the other sword moves to Primary. Repeat with a queued cursor, an attuneable weapon, an evolving weapon and an augment. Try a shield, a one-hander and a weapon restricted to another class. Count both items before and after each attempt.
3. Cross into West Commonlands and relog. Inspect both weapons, their visible models, augments, attunement and inventory slots. Activate a bandolier with the pair equipped, try changing a Paladin epic grip, and repeat with Secondary empty. On a disposable character, refund the AA or release Berserker with the pair equipped. Verify the second weapon is recovered exactly once, its stats and swings stop, and the refund is correct. Repeat with occupied pack slots and an occupied cursor. If every safe return slot is full, the refund or release must ask for space before committing.
4. Fight a **sand giant in South Ro** with Berserker, then Berserker/Paladin and Berserker/Paladin/Rogue. Use ten matched pulls per loadout with the same weapons, buffs and target level. Compare one 2H, the pair, and the Paladin shield setup. Repeat with base and Ascended gear. Capture per-hand attempts, hits and procs, incoming damage, healing, time to kill and ending HP/mana.
5. Against a **froglok dar ghoul knight in Lower Guk**, isolate Slay Undead from normal critical hits. Use a QA-issued Lunar Lance (7517, 24 damage, 32 delay) as the two-handed piercer. The disposable content database confirms the item and its class mask. Its availability from a Classic player source is unverified. Exercise the Rogue skill button and auto skill from front and rear. Test two slashing weapons, two blunt weapons and the lance in each hand. Swap the stronger weapon between hands, then try one unpaired 2H and a normal 1H piercer. With Backstab skill and target fixed, compare two piercers and a mixed lance/sword pair in both orders. A lower-damage piercer can win after the 140% and 75% modifiers. Check that one strike uses one weapon and honors target immunity.
6. Repeat on **Lady Vox in Permafrost** on an isolated test server. Hold gear and AA spend constant except for the tested purchase. Record time to kill or wipe, HP/mana remaining, Backstab burst and healing per minute. These encounter and native-client checks need player results before balance sign-off.

## December 5 release artifacts and recovery

Install the matching candidate zone and compiled AA policy with the [guarded AA migration](../../releases/berserker-twin-grip/aa-forward.sql) and the matching RoF2 `dbstr_us.txt`. The [content generator](../../../tools/berserker_twin_grip_aa.py) now generates the updated direct-equipment text from signed game 2026120501 or 2026120502 using `--client SIGNED_DBSTR OUTPUT_DBSTR`. The December 5 shipped text SHA-256 was `8a6b6635a32f4d7b8f5ee950d2ba6c4d164c25db7a4b91922a807f3830a3e95f`. The [native build receipt](native-build.json) records the verified zone, matching world/shared_memory and the retained source inputs. Exported server binaries are in `E:/EQ_Local_Dev/artifacts/berserker-twin-grip/server-level-one/`. The matching unsigned RoF2 text is in `E:/EQ_Local_Dev/artifacts/berserker-twin-grip/client-25pct/`. No item definition or spell text changes. The pool gains exactly family 30205 and rank 49984, for 574 families and 2,112 ranks. Fully exit EQ before using the candidate text. A quest reload alone cannot activate the native combat change. On rollback, first recover all two-handed offhands with the grip-aware code and account for purchased ranks and points. Keep saved items and augments intact. Production deployed gameplay commit `de5575c38` with signed game release `2026120502`. Fully exit EverQuest and press **Play** to obtain the paired client text. [Deployment verification and recovery](../../releases/berserker-twin-grip/README.md).

### Reproducing the checks

From the checkout, run `python tools/berserker_twin_grip_aa.py --check` and `python -B -m unittest discover -s tools/tests -p "*twin_grip*.py"`. The [MariaDB rehearsal](../../releases/berserker-twin-grip/rehearse_aa.py) uses a disposable database. It covers a fresh install, upgrading an owned level-50 candidate rank to level 1 and replaying the update, an orphan, a conflicting chain, a partial write and a changed price. The [native Backstab fixture](../thj-backstab/backstab_boundary.cpp) exercises the combat packet, hand selection and hit submission, including swords and mauls. All 78 candidate packet-to-hit controls passed. An ordinary one-handed piercer that previously submitted 108 now submitted 135. The [measurement output](backstab-controls.json) records each strike and the source fingerprints. The equipment tests also exercised a real MariaDB inventory and evolving-item definition in session-local tables. An occupied destination preserved both rows. The shared melee dispatch also passed the bow regression (117 scenarios), 21 combat skill and reuse tests, and both melee damage policy tests.

The level-one purchase tests cover a character without Berserker, an 8-point wallet, a 9-point wallet, a held Berserker and repeat purchase. The native equipment test covers a legal pair and a level-restricted offhand on a level 1 character.

The player guides cover equipment, commands, multiclassing, combat, Features and Recent changes. Home already links those guides. The item and zone catalogs have no new entries. The wiki source ledger has a historical review backlog dating to October 24. A staged wiki build against the December 5 THJ guide produced 631 files. Only the six articles and search index changed. Two inherited public-language checks still flag existing release labels. Every label count matched its predecessor for every article and search entry. Public publication and player acceptance are separate.
