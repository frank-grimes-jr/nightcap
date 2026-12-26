# The Road to Velious

December 26, 2026. Source candidate for the regular Nightcap world. No
shared data, server, launcher or public website has been changed by this work.
The separate Single Class world keeps its own data and deployment decision.
Native client, encounter balance and player acceptance remain open.

## Play the unlock

1. Use a normal level-60 character with **The Road to Kunark** completed.
   Hail the Ancient Chronicler in the East Commonlands tunnel. Choose
   **Expansion quests**. Check for **The Road to Velious** in the Quest
   window before fighting. Test a full journal and a level-59 character too.
2. Defeat Venril Sathir in Karnor's Castle, Trakanon in Old Sebilis and
   Drusella Sathir in Howling Stones. Use public encounters or personally
   credited Raid objectives. Try a Grind kill first and verify no credit.
3. Defeat either Gorenaire in the public Dreadlands or Talendor in the
   public Skyfire Mountains. Any order works. Stay alive and within 200 units.
   Camp partway through and verify that each completed objective persists.
4. Check that **Phara Dar** becomes active only after all four counters
   are complete. An earlier kill must give no credit. Hail the Chronicler
   now and confirm the quest stays active. Camp and check the new objective
   again. Enter public Veeshan's Peak from Skyfire. Check the inner doors
   with a guardian up and again with all five down. Defeat Phara Dar
   alive and within 200 units. No Keeper run or Raid completion is required.
5. Hail the same Chronicler in public East Commonlands. Verify completion
   in history and after reconnect. The cap remains 60. Another character
   on the account must still earn access. Verify that your progress, AAs,
   book, currency, equipment, titles and past dungeon credit remain intact.
6. Reopen Brynn Valeward for Divine Glory and Holyforge. Check Chloroblast
   at Faelira Willowbend and Astrid Winterhorn. Check a secondary class,
   a lost class, a stale window and a character with only Kunark access.
   Aegolism stays a drop. Look for the two Wizard quests with the Dragon
   Sage in Western Wastes and Lawyla in Skyshrine.
7. Use Ionie in North Ro to reach Iceclad Ocean and Kurione to return.
   Try Merrin for Great Divide and both tunnel casters for Velious. Check
   that an unearned passenger cannot use a group port or saved link.
8. Visit the public Coldain quest givers in Thurgadin and Eastern Wastes.
   Hail Loremaster Sarl, Grand Historian Thoridain and Garadain Glacierbane.
   Verify faction, dialogue, hand-ins and returns. Test Skyshrine and Kael
   faction armor separately. Keep the original factions and rewards.
9. Enter Kael from Eastern Wastes and Wakening Lands on two qualified
   characters. Check for a shared stock city and correct return paths.
   Test Skyshrine separately. Use the Everfrost passage and original
   waypoint for the old foyer. Check both layouts after a saved resume.
10. Check the six new Keeper checklists, 19 discoveries, all three titles
   and the Waypoint Master. Confirm old Raid saves, the five original Peak
   guardians and the public Hole still behave as before.

| Component | Detailed checks and installation |
| --- | --- |
| Credential and retry | [Journal, exact NPC and spawn IDs](journal.md) |
| Class permissions | [Eight merchants, 77 assignments and acquisition routes](spells.md) |
| Routes and shared Kael | [Dock, ring, spire and zone line checks](travel.md) |
| Dungeons and titles | [12 journals, all objectives and coordinates](instances.md) |

## Combat and AA boundary

No existing NPC health, level, damage, ability, spell list or AI tuning.
The six new noncombat Keeper definitions inherit the existing template.
Named objectives select existing spawn and NPC pairs. The original bosses,
stock quests and their drops remain the source of progression. No balance
conclusion follows from static checks. During owner QA record the held
classes, AA spend, gear, pets, healing, pull, time, ending resources and
failure cause before proposing tuning.

The pinned AA database has zero expansion-2 ranks. Both destination checks
preserve the 2,112 allowed ranks across 574 families, their prices, paths
and prerequisites. The existing free Dimensional Armory rank 16001 has a
level-50 exception in the source and tests. The other 2,111 remain level 1.
No Velious rank or level gate was added. Sympathetic Strike and Healing
remain at rank 1. Keep the original 1,308 compatible spell IDs and 361
Kunark class assignments. Spells, items and NPC combat data require no edits.

## Staging and recovery

1. Check the destination, AA, spell and expedition generators below. Compare
   the actual target with the December Kunark releases, active quests, current
   source hashes, custom dungeon data and map hashes. LocalDev lacks the
   210 Kunark offers and later expedition data. It is unsuitable for running
   this delta unchanged. Never replay an initial Kunark installation on
   an occupied database.
2. Rebuild the shared content service, world and zone over the target's
   authenticated native source. Rebuild shared_memory with the same sources.
   World login and zone transfers both call `WorldContentService::FindZone`.
   An old process can direct an ordinary Kael foyer visit to the stock city.
   Use all files in the [destination](../../config/velious-destination.json)
   with the established native task, dungeon and zone state interfaces.
   Verify the active world and shared-memory rule catalogs and caches.
   No new rule name, item layout, client file or patch channel is required.
   An era change needs the full game restart and normal content/cache checks.
   A quest or rule reload alone is insufficient.
3. For a separately authorized installation, verify headroom, hold admissions
   and maintenance locks, drain to zero, stop writers and verify a fresh backup.
   Capture exact task preimages with the [9841 compiler](journal.md) on
   that target. Compare the existing 1,957 fixed offers, 33 Keeper entries,
   100 destinations and Kael stock before applying anything. Check the
   installed scripts and active spawns for both Wizard quests, Coldain,
   Skyshrine, Eastern Wastes, Kael and the ice crossing. Verify that the 20
   ordinary Velious zones require expansion 2 without a bypass, including
   Sleeper's Tomb. All five Kael crossings must be nonvirtual.
4. Apply the generated 9841 forward SQL, [fixed offers](spells.sql),
   [Keeper and waypoint additions](../../server-mods/sql/2026-12-26-velious-expeditions.sql)
   and [Kael reservation](kael.sql) separately under the stop. Require each
   receipt before proceeding. Install matching plugins and quests using
   the configured paths. Apply [era.json](../../era.json) through the
   target's declarative release process last. Never cap or reset characters.
5. Compare all original NPC rows and ability tables, player state and saved
   runs. Check task 9841 and six activities, 1,987 fixed offers, 39 dungeon
   entries, 119 destinations and the owned instance. Verify expansion 2,
   both level ceilings 60, AA policy, the two original Peak conditions
   (1 enabled, 2 disabled), runtime hashes, worker count, clean logs and
   the expected market transition before reopening. Keep the Kael stock
   content flag disabled globally.
6. On drift or uncertain acknowledgement, hold admissions and inspect actual
   committed state. Never replay a write on assumption. Before play, restore
   only verified, unreferenced additions with the paired previous runtime.
   After activity preserve every credential, instance, corpse, discovery,
   inventory, journal and receipt. Keep instance 30113 reserved and use a
   compatible forward repair. No individual zone kills or player restores.

## Repeatable source checks

From the gameplay checkout run these offline checks. The compile script uses
the retained private Linux build environment and an isolated directory.

```powershell
python -B tools/personal_era_policy.py --check --era 2 --max-level 60
python -B tools/kunark_destination.py
python -B tools/velious_destination.py
python -B tools/velious_spells.py --check
python -B tools/velious_expeditions.py --check
python -B tools/aa_tbs_policy.py --check
python -B tools/sympathetic_eras.py --check --era 2
python -B tools/type7_drops.py --check
python -B -m unittest discover -s tools/tests -p "test_velious*.py"
python -B -m unittest discover -s tools/tests -p "test_personal_era*.py"
perl tools/tests/kunark_peak_seal.t ./server-mods/quests/veeshan/player.pl
python -B docs/velious/compile_zone.py
```

See the [milestone report](../milestones/phase-earned-velious-report.md)
for evidence, deferred checks and the separate wiki source.
