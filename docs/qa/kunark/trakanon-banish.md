# Trakanon in Old Sebilis · December 21, 2026

The owner reported being banished before they could engage. The original
spawn (zone 89, spawn 18439, NPC 89154) and the Undead Bard summon (89181)
are the only users of list 46. Both are level 65. No list inherits from it.
The LocalDev and read-only OVH captures agreed at review time. Spell 855
is Trakanon’s Touch, a teleport within Sebilis with a 30-second recast on
this list. The Fabled NPC (89196) uses list 1333 and spell 6791 separately.

## Verification

- Run `python -B tools/tests/rehearse_trakanon_banish.py -v` with Docker.
  The isolated MariaDB fixture checks the exact one-row difference, rollback,
  duplicate operations, key reuse, missing action and seven drift cases.
  It includes a separate user of spell 855 on an unrelated list.
- LocalDev applied the [migration](../../../server-mods/sql/2026-12-21-trakanon-banish.sql)
  after verifying the full dump `peq_trakanon_local_20261221_104433.sql.gz`
  (SHA-256 `75c4023646f93e03f529014a461ef696736673fea0c40aae30821fd1cc408482`).
  Of 7,132 rows compared across NPC spell lists, entries and selected NPC,
  spell and loot records, only entry 1270 disappeared. Both level 65 NPCs
  now resolve to 856 and 857 with attack proc 993 at the existing chance of 18.
  A second query found zero teleports on either NPC, one on Fabled Trakanon
  and the original Tooth (7276) and Strings (20526) loot entries.
- Zero players and no zones loaded. All 12 workers retained their process
  identities. Each logged a skip for NPC Spells (18). No Sebilis load
  appeared in the current world or worker logs. Expect a fresh list read
  on first spawn. No claim of a loaded-zone refresh or combat acceptance.

## OVH live QA

The owner authorized main and OVH for live testing. The [release receipt](trakanon-banish-production.json)
covers main eaf4375a1. Entry 1270 was present before maintenance. Recent
Sebilis activity meant an idle worker could retain it. The gateway closed with zero players.
After the drain, the game stopped for the backup and SQL. The same game
container restarted. Admissions reopened at 16:06:09 UTC.

The other 5,218 NPC spell entries and 1,981 checked list, NPC, spell
and loot rows matched. All 49 protected groups and 6,959 saved rows
survived. The market advanced from epoch 204 to 205 once. The first
periodic refresh, 12 zone workers and three other game workers passed.
Database, web and tunnel stayed up. A separate query at 16:06:21 UTC
confirmed zero teleport spells on both level 65 NPCs. Fabled Trakanon
retains one. Tooth 7276 and Strings 20526 still have their 100% entries.
Owner combat acceptance is still open. Keep the production backup private.
Do not replay the activation operator.

## Activation and recovery

Use a fresh verified target backup and keep content writers out during the
change. From the checkout root in one MariaDB session on the intended PEQ,
run the following only for an authorized activation.

```sql
SET @trakanon_action = 'apply';
SOURCE server-mods/sql/2026-12-21-trakanon-banish.sql
SELECT id, spellid FROM npc_spells_entries WHERE npc_spells_id = 46 ORDER BY id;
```

Expect 1266/857 and 20216/856. For recovery set the action to `rollback`
and source the same file once. Expect 1270/855 back with its original values.
The unique keys protect newer rows. Stop on a mismatch and inspect the list.
Preserve player data, respawn timers, saved runs and corpses.

After either direction, account for cached NPC spells. With an empty
loaded zone, verify the native NPC Spells reload and both Trakanon NPCs.
World requires a booted zone for type 18. An idle worker can skip it.
If a prior load could have cached the old list, use a controlled empty
game restart during approved maintenance. Never kill a single zone.
See `world/zonelist.cpp`, `zone/worldserver.cpp` and
`ZoneDatabase::GetNPCSpells` in `zone/mob_ai.cpp`. No quest change,
shared spell or item cache rebuild, new binary or client download.

## Owner in-game checks

1. On a non-GM Kunark character, approach regular Trakanon in public Old
   Sebilis. Pull from range, close to melee and fight for at least 90 seconds
   if possible. Check the opening pull and subsequent casts. No Trakanon’s
   Touch or teleport to another room. Fear can still move the character.
2. Repeat in private Sebilis. Verify ordinary aggro, Blinding Fear, Poison
   Breath and Deadly Lifetap over repeated pulls. On a successful regular
   kill check for one Tooth and normal credit. Heartscale remains a chance.
3. On the Bard epic step, hand the Mystical Lute Body to An Undead Bard
   in Old Sebilis. Verify its return and defeat the Bard. Check that the
   summoned Trakanon also cannot banish and drops Undead Dragongut Strings.

## Wiki review

Staged on `feature/trakanon-guide-1221` over the December 21 library release
at `faddba8ee`. Reproduced all 967 released hashes using the retained line
endings of the two bundled assets and original catalog inputs. Only Kunark
raids, Features, Changes, Recent changes and search differ in the new build.
Home, commands, dungeon access, generated item and zone pages, numeric
catalogs and dynamic readers need no edits. All 38 Python checks and the
search and library Node suites passed. The live deployment matches the staged guide
82079c0be. Public wiki publication remains separate.

`check_refresh.py --ref HEAD --include-worktree` against the gameplay
checkout flagged the two audit files, this note, receipt, migration and test plus
the existing wiki branch differences. Reviewed those separately against
the library release. The guide checkout also flags the new comparison
in `wiki/changes/topics.json`. Keep the published ledger at its prior revision.
