# Kunark Archaeologist

December 20, 2026 · Main 75767aa02 is live on OVH for player testing.
The [production receipt](production.json) records the stopped backup, installed
rows, worker hashes, market and cache comparison. The release confirmed an open gateway at
2026-12-20 16:14:42 UTC. The game image and signed client 2026121906 stayed in place.
Reconnect with the current client. Existing spawns keep their rolled loot.
New rolls use the updated tables. Player and balance acceptance remain open.
The [player guide review](wiki.md) remains private.

## Player contract

Each character can finish each route once. The first completed route unlocks
**Kunark Archaeologist** in the suffix picker, without changing the worn title.
The first successful character per quest also gets a yellow world announcement.
This extends title eligibility beyond the [original server-first rule](https://www.everquest.com/news/restored-kunark-quests-eq-february-2017).
Use [the ten reference guides](https://everquest.allakhazam.com/db/quest/8466)
for the original objectives. Nightcap uses its own text, placement, encounter
availability, faction adjustments and rewards.

Complete The Road to Kunark (personal task 9840) and wait for server expansion 1.
Hail a contact in the public zone or say `progress`. You can start by bringing
the exact requested items. Guidance and item custody replace a task log. There
are no class, race, charm or faction requirements to speak or trade. Hostile
neighbors still matter. Existing held-class equipment rules still apply.
These neutral contacts keep solo routes available without granting faction
bypasses to other NPCs. Seshkar, Nastiria and Auraline's Echo accept direct
trades. Original hostile Auraline 64037 is unchanged.

All items on a step must be offered together without coins, augments or extras.
Clear the cursor first. The native trade bucket returns rejected items. Four
quality bands can satisfy a normal hand-in only where the stock name and
offset agree. Use the specified quest container in Experiment mode for
combines. The five no-fail recipes each consume one container on success.
Take care with Lore copies when using a ruleset that enforces them.

## In-game QA

Run on an isolated server with two ordinary characters after a fresh install.
Test the complete sequence in each row. Inventory transfers, not dialogue alone,
advance each route. The [route catalogue](../../../config/kunark-archaeologist/quests.json)
lists the exact items and quantities in order, including the container recipes.
[World data](../../../config/kunark-archaeologist/world.json) gives all 50 homes
and the full drop matrix. In-game /loc order is Y, X, Z.

| Start and zone | Checks along the route | Expected final reward |
|---|---|---|
| [Taluran the Mindful](https://everquest.allakhazam.com/db/quest/8459) in Firiona Vie | Recover the pendant, disk and oath. Visit Drethall in Burning Woods with the wrap and three repairs. Return with the mended staff and both silks. | War Staff of the Righteous |
| [Zreksan](https://everquest.allakhazam.com/db/quest/8460) in East Cabilis | Recover ore, beads and Nadira's femur. Take the staff, vial and blood to Tikesh. Return with the runed staff and chant. | Staff of Pain 910767 |
| [Vitratul K`Reil](https://everquest.allakhazam.com/db/quest/8461) in the Overthere | Deliver four scrolls. Bring the words, crystal and essence to Nureya. Return both orbs. | Arcane Orb of the Dark |
| [Kuughrak Bonecrush](https://everquest.allakhazam.com/db/quest/8462) in the Overthere | Say `assistance`. Give Dajrool in Firiona Vie the note and handle, then Rusdai's bracer. Combine pages 15, 17, 18 and 22. Deliver journal and hammer to Kuughrak. Take commission and both blades to Nureya. Return with enchanted blade, spikes and spine. | Kuughrak's Blade |
| [Dithgar Irongut](https://everquest.allakhazam.com/db/quest/8463) in Firiona Vie | Exchange prayer and book. Take orb and essence to Seshkar in Trakanon's Teeth. Bring shield and stone to Dithgar. Take vows to Auraline's Echo in Kedge Keep. Seal mallet and handle, return the box there, then take the hammer to Dithgar. | Defender of the Faithful Heart |
| [Levaios Duthall](https://everquest.allakhazam.com/db/quest/8464) in Firiona Vie | Turn in three lore volumes. Trade the charm to Nastiria in Kaesora. Seal Fierfly Candle 6293 and return the box. Bring the sphere, orb and globe to Levaios. | Shield of the Primal Mind |
| [Rthsirez](https://everquest.allakhazam.com/db/quest/8465) in East Cabilis | Turn in the hide scroll. Bring the words to Sarviksa. Seal inkwell and essence in the bone box. Trade it back, then take invocation, ore, battleshield and tome to Rthsirez. | Sacred Shield of Dread |
| [Tezrisz Sirrik](https://everquest.allakhazam.com/db/quest/8467) in East Cabilis | Deliver the tome. Trade potion and skull to Sarviksa. Return the skull. Seal talons, branch and hide. Trade the chest for a hilt. Give Sarviksa the hilt with two separate canines. Return hilt and serrated blade. | Fanged Blade of Sirrik |
| [Ayslare N`Vor](https://everquest.allakhazam.com/db/quest/8468) in the Overthere | Bring three texts to Shandral, including The Dark Invocation 6542. Give Ayslare the lore and defender. Take Dreadeye, horns, ore and beads to Shandral. Return the shield with Tatrinek's Curse. | Shield of the Dark |
| [Kaelana Ivyshae](https://everquest.allakhazam.com/db/quest/8469) in Firiona Vie | Earn a separate Torn Journal from Dajrool and bind the four pages. Give the journal to Kaelana. Take sigil and agreement to Iryal. Return the Ancient Blade 910771 with ivy and mist ore. | Ivyshae Blade 6287 |

1. Check all hails and directions, safe approach, ground height, sightlines,
   navigation, actual loot frequency and respawn timing. Confirm public Kedge
   and Hole contacts and encounters. Confirm no unrelated zone gains the new
   loot. Compare actual times and resource use for a melee hybrid, pet caster
   and healer with legal Kunark ranks, pre-raid gear and ordinary buffs.
2. Test a locked character, a private copy, wrong NPC, an extra item, coin,
   an augmented shield, one canine, a partial journal, and unrelated Ancient
   Blade 20670. Expect no consumption, title, XP, faction or advancement.
   Check normal, Polished, Exalted and Ascended shield trades separately.
3. On each first completion check one base item, faction, 10,000 raw quest
   XP before normal server modifiers, and one world announcement. Repeat the
   final hand-in and check the items return with no additional credit.
   A second character should earn the same item and suffix without a second
   announcement. Check title selection, zoning, camp, login, and the existing
   Explorer, Pathfinder and Packwell suffixes. Hail again to retry a failed
   title grant. Expect 10/10 after all ten. No quest grants an AA directly.
4. Verify click casting times, unlimited charges, proc levels and effective
   held classes. The two monk weapons, two swords, four clickable shields,
   one focus orb and stock Ivyshae Blade grant no automatic tier upgrade.
   The existing blade keeps its current stats without the later Divine Wrath
   proc. The orb uses Improved Damage III (2338) in place of the absent
   Arcane Enhancement. The old 2HB Staff of Pain 36821 remains untouched.
   Check interactions with existing weapon procs, spell caps and pet sustain.

## Build and activation

From the checkout, use a **new** directory for each build. The compiler checks
reachability, quantity limits, stock names, role mappings and duplicate trades.
It emits a manifest, three SQL scripts, two Perl plugins and 20 numeric scripts.
The playable bundle is generated. Deploying only the tracked plugin is incomplete.

```powershell
python -B tools/kunark_archaeologist.py artifacts/archaeology-qa
python -B -m unittest discover -s tools/tests -p 'test_archaeologist*.py'
perl tools/tests/kunark_archaeologist.t artifacts/archaeology-qa
python -B tools/tests/rehearse_archaeologist.py
```

The rehearsal reads only LocalDev content and schema and uses a new isolated,
networkless MariaDB with no player data. Never aim the test mutations at PEQ.
Use an authorized maintenance window and the current runtime operator for
installation. No deployment authority is implied by this document.

1. Match the reviewed bundle hashes and the installed personal_era plugin,
   native hand-in and title bindings. Verify stock and numeric script precedence
   including Lua. Refuse conflicting IDs, files, titles, loot owners or cached
   spawns. Back up PEQ, current quest files, client pairing and caches. Close
   admissions, drain, then stop the game as a unit. Preserve corpses, active
   instances, player state and unrelated saved spawns. Use fresh public zones
   or the operator's reviewed per-zone reconciliation for restored populations.
2. Run `forward.sql` in a fresh MariaDB 10.11 session on the selected content
   database without force. Schema preparation creates three InnoDB tables.
   The content transaction refuses replay and records every owned row's digest
   by table. Apply `verify.sql` before opening. Copy both plugins and all
   numeric zone files under the active /srv/nightcap tree. Keep the existing
   personal-era plugin. Refresh all item, loot and spell-related shared caches
   through the paired startup routine and refresh title and zone state on
   clean boot. The package supplies no binary, rule or client update. Verify visuals in game.
3. Verify the manifest on the target and run the checks above before wider
   release. Recheck the primary title picker, spawned NPCs, existing EPIC
   scripts, restored saves and market lifecycle. Do not kill a zone worker.
4. Before opening only, stop the candidate, run `rollback.sql`, remove only
   matching bundle files, restore prior cache pairing and rebuild. The inverse
   checks the afterimage, deletes only owned content and retains empty schema.
   It refuses award history, title ownership and drift. After any player access,
   preserve all receipts and inventory and repair forward instead.

## Receipts and failure handling

`nightcap_archaeology` reserves each character and quest before a final exchange.
A known native rejection releases the reservation. An unconfirmed reward remains
pending for review. Only a verified cursor result can complete the receipt.
`nightcap_archaeology_firsts` uniquely records one winner per route. Normal
title set 112 (title 995700) leaves the existing 77 custom achievements intact.
A disconnected database, process exit or lost acknowledgement can separate
inventory, receipt, title, faction, XP and broadcast. There is no cross-system
transaction or automatic replay of uncertain grants. Inspect the receipt, trade
history, inventory and saves before a targeted repair. Never automatically
delete a pending claim or restore an earlier player snapshot.

See [verification](verification.md) and [wiki review](wiki.md).
