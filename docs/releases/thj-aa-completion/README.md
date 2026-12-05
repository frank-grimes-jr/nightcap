# December 5 · THJ alternate advancement

OVH is running the AA implementation from main `32313f239` with signed client release `2026120501`. The world and twelve zone workers passed the production checks. Both retained travel bindings were verified, including Ancient Attunement to the East Commonlands tunnel. Fully exit EverQuest and press **Play** in the launcher before testing. Player verification and balance acceptance remain pending. [Production receipt](ops/production-status.json) · [Verified production catalog](ops/catalog-verified.json)

The comparison starts at Nightcap main `1884c7694` and the 566 named families in the [archived THJ builder](../thj-all-class-aa-20261019/thj-ranks.json).

## What players can learn

| New ability | Classes | Acquisition and behavior |
|---|---|---|
| Consume Item | All 17 classes | Free login grant. Feed one matching cursor item to the equipped Power Source training item. The item transfer and training progress commit together. Five-second reuse. |
| Situational Awareness | All 17 classes | Five ranks at five points each. Gain 100 additional units of detection range per rank. Use Track or `#awareness` for the north-up NPC map. A numbered selection can provide a Find route. |
| Dimensional Armory | Any held Magician | Free at level 50. Summon the ring, then right-click it to deposit or recover equipment for the Magician pet. One-hour AA reuse. [Ring and custody checks](../thj-aa-completion-20261205/dimensional-armory.md) |
| Troubadour’s Weapon Mastery | Any held Bard | One free rank adds 10 percent physical skill damage. The historical ID is occupied, so the new family has its own ID and leaves existing ownership intact. |
| Return Bash | Any held Warrior or Paladin | Three ranks cost 3, 6 and 9 points. Ripostes have a 20, 35 or 50 percent chance to bash. Riposte chance also increases by rank. |

The production catalog contains **2,111 usable or grantable ranks across 573 Nightcap families**, including existing Nightcap abilities. The [family-by-family audit](coverage.csv) accounts for all 566 THJ families and all 2,085 archived rank records. Nineteen families gain missing THJ classes. The [combat ledger](POOL.md) covers their costs, prerequisites and Classic effects. Thirteen charged glyphs use the AA wallet and expendable charge route. Ancient Attunement still gates to the East Commonlands tunnel. Family 331 remains Nightcap Origin. Combat Fury uses the strongest held class variant, and Mastery of the Past restores all six archived spell thresholds. Holy Shield and Innate Enlightenment retain their existing equivalents. Spell Casting Subtlety follows THJ’s later retirement.

The [seeded balance rehearsal](balance.md) compares 384 pairs of combat windows and nine Headshot controls. At Ascended gear, one landed Volatile Mana Blaze on the Warrior/Cleric/Wizard profile rose from 7,528 to 9,033 damage at the same 1,882 mana cost. Its Tenacity profile ended the 24-second pressure window with 202 more HP on average. Matched rare and raid targets received zero Headshot bonus. These are model results. The [inventory and cooldown checks](consume-and-cooldowns.md) cover successful feeding, rollback, clock overflow and what to inspect on the native hotbar.

## Reward provenance

| Original acquisition evidence | Production behavior |
|---|---|
| Six Omens of War Muramite Proving Grounds group trials | The existing `lua_modules/mpg_helper.lua` records character-specific wins in `mpg_group_trials` and awards Trials of Mata Muram (466). A reconnect can recover a missed grant from the six persisted win bits. |
| Five Dragons of Norrath tiers per faction | The original `lua_modules/dragons_of_norrath.lua` and faction quest handlers check character flags and faction, granting families 471–480. The existing faction reconciliation and hail recovery remain in place. |
| Fourteen veteran milestones | Nightcap’s existing global-player veteran route uses the account creation time and Dragons of Norrath availability. The server checks the original year 1–14 milestones independently and retries missing earned grants. Missing and future creation times earn zero years. |
| Eight Enchanter families and three ranks of Gnome Tinkering Mastery | The actual scroll/book click verifies item, character, level, ownership and cost. The original merchant listings, crafting recipes and Rylin’s hand-in supply the items. [Item IDs, merchants, levels and QA](../thj-aa-completion-20261205/aa-learning-items.md) |

The [expendable glyph guide](glyphs.md) lists the thirteen purchased charges, completion and interruption behavior, and the recovery boundary if a worker exits during delivery. [Read-only LocalDev preflight](local-content-preflight.json) records the AA transaction groups, installer digests, ring ID and aggregate Hunter ownership check.

The following **13 archive-only families** await corroboration of their THJ award route. A retail quest, item or class restriction by itself cannot identify how THJ granted its version.

| Archived family | What remains unverified |
|---|---|
| Curse of Blood (488) | Which THJ raid completions earned each of the three archived ranks. |
| Holy Warhorse (572), Unholy Warhorse (573) | THJ’s distribution of the prerequisite mount entitlement or barding. |
| Harmonic Dissonance (574) | Whether THJ retained the Prophecy of Ro progression hand-in. |
| Six Drakkin breaths (590–595) | THJ’s heritage-specific award flags and rank progression. |
| Hero’s Barracks (704) | THJ’s mercenary recruitment reward and usable extra slot. |
| Summon Tome of the Hero’s Journey (1687) | The THJ award trigger for the native tome ability. |
| Rapid Defiance (3600) | How to earn the grant-only family and how it related to Hastened Defiance. |

## Pairing and recovery

The release pairs world, zone, shared_memory, both quests, the AA catalog, item and spell caches, and the two RoF2 text assets. The shipped launcher verifier checked the public signature and all 150 hosted files. The two updated files matched the tested output and the other 148 retained their published descriptors. [Hosted verification](client-production/hosted-verification.json)

To reproduce the unsigned files from the two signed predecessors, run `python tools/thj_aa_client.py --dbstr <release-dir>/dbstr_us.txt --spells <release-dir>/spells_us.txt --out <candidate-dir>` from the checkout. The tool accepts separate input directories for assets carried forward from earlier releases. Verify the output digests before pairing.

1. For an authorized rollout, use the supported full maintenance procedure with admissions closed. Back up PEQ. Confirm the actual four AA tables, target item and both spells against the installers’ guards.
2. Install [the five new families](custom-forward.sql), [the pool/rank and spell updates](pool-forward.sql) and [the ring](../../../server-mods/sql/2026-12-05-dimensional-armory.sql). Refresh item and spell caches and restart the matching world and all zones with the updated quests. The rehearsal verifies individual transaction rollback and idempotent replay. Resume a partially applied release with all guards in place before reopening.
3. Pair `dbstr_us.txt` and `spells_us.txt` with the same release, then fully exit the test client and relaunch. Signed release `2026120501` supersedes `2026120401`.
4. For rollback after play, close admissions, stop writes and use the [after-play rollback](pool-rollback-after-play.sql) to revert the widened class masks and Combat Fury effects before starting the earlier binaries. Restore their matching quests, item/spell caches and client assets. Preserve all earned rows, rank identities, prices, pet equipment and inventory progress. The earlier policy makes later ranks dormant.

## In-game QA

Automated coverage includes a real MariaDB feed and rollback, ring custody, original scroll/book purchases, Lua login and leveling, Perl Chronicler adoption and release, 23 server cooldown regressions, a byte-level RoF2 AA packet fixture and 50 native-client checks. The skill attack fixture exercises Return Bash on ordinary and mixed Monk builds. The SQL rehearsal compares the complete four-table AA catalog. The RoF2 asset check independently compared the signed input files with the unsigned candidate. [Content rehearsal](sql-rehearsal.json) · [Asset hashes](client-verification.json)

1. In East Commonlands, use an existing character and a fresh character. Verify the Ancient Attunement hotbutton still takes both to the tunnel. Buy Situational Awareness on a Warrior. An ordinary visible NPC around 450 units away should enter range at rank II. Follow a number on `#awareness`, test a despawned or expired selection, and repeat on a build holding Ranger.
2. Feed a duplicate with Consume Item. Check the item in Power Source, the cursor stack, the next queued cursor item, and the training XP after camping. Repeat with a different base item, an augmented donor, an empty Power Source, and a finished recipient. No failed feed should spend the item or start its cooldown.
3. Visit the Ancient Chronicler in the East Commonlands tunnel with a level-50 Magician secondary. Test the [22-slot ring](../thj-aa-completion-20261205/dimensional-armory.md) with and without a summoned pet and after releasing Magician. Repeat the access check at level 49.
4. In the Arena, test a Bard with and without Weapon Mastery using identical gear and physical skills. On Warrior, Paladin and a build holding Monk alongside either one, log ripostes against an ordinary attacking NPC. Verify Return Bash for all three ranks, then release and re-add the class and inspect points and ownership.
5. Compare the [rated combat builds](POOL.md) on level-appropriate regular NPCs and protected bosses. Test glyph purchase, interrupted and successful activation, charge depletion, repurchase, relog, and the cooldown for a NEC/WIZ/MAG build with more than 100 eligible families.
6. Test account-age boundaries, both DoN factions, two distinct MPG wins plus a repeat, and a previously flagged character missing a rank. On an era/level-enabled QA character, run Rylin’s hand-in and one Enchanter merchant and recipe route at the original levels. A Classic level-50 character is a negative control for the late books and missions. Confirm archive-only families cannot be purchased.

The six updated guide articles cover progression, pets, equipment, commands, features and recent changes. Their build rendered 624 pages and passed the repository and search checks. The public wiki package remains staged. The homepage already links to progression, and the summoned ring is outside the zone-drop catalog. [Guide verification](wiki-source-verification.json)

The wiki build produced 624 pages and its 20 article/refresh tests passed. The working-tree refresh check also flagged historical changes since the October 24 ledger. This review covers the AA candidate. The broader source ledger retains its original review date.

The private release-source review ran locally. Headless Claude review of that material was unavailable under the workspace sharing permissions.

The shipping-source implementation is `0b5041fff` plus `9d9c80709`. The initial dev rehearsal used `60c1b986e` plus `e2fa0f109` on `32e7dca9e`. It passed all 22 dev cooldown tests, the original-price glyph lifecycle checks on all 13 families, the disposable MariaDB rollback checks and 22 Chronicler adoption/release assertions.

Clang also accepted all 14 changed native units against that dev source, including the command and Lua unity members. [Initial dev verification, source fingerprints and compiler logs](dev-verification.json)

During the build, dev and test acquired the production prerequisites and newer compiled reward expectations for rounded items. Integration `88242ec87` merges the AA implementation onto dev `c3160c5ad`. All AA native sources match the feature. The two differing native files are the newer Dungeon and Last Lantern reward headers. The test predecessor is `e784a7d34`. Keep its existing reward SQL and cached item values paired with these headers.

The full build against the retained December 4 environment linked world, zone and shared_memory. All three passed dynamic dependency checks. The zone reached the expected configuration check in an empty directory. The isolated CMake target also includes the retained `#sortbags` implementation. All 28 changed native inputs and the three exported hashes are in [the shipping-baseline receipt](native-build.json).

**For the current test branch**, use the zone in `artifacts/thj-aa-completion/server-current-dev/`, world and shared_memory in `artifacts/thj-aa-completion/server/`, and the unsigned RoF2 pair in `artifacts/thj-aa-completion/client-v3/` of the feature checkout. Ninja identified one consumer of both newer reward headers. That component was recompiled with the current dev definitions and relinked with the verified AA objects. The combined zone passed dependency, startup and export hash checks. The two AA catalog generators, archive audit, nine contract/custom-AA tests, four release-binding tests and fifteen wiki tests also passed on the combined source. The separate rounded-item build requires a matching item catalog. Production uses the shipping-baseline build recorded above. [Combined test receipt](current-dev-build.json)
