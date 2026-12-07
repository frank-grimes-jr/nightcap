# Master Yael placement and isolation research

Reviewed December 6, 2026 against main0a346f8 and fresh public production
NPC/spawn reads. This is research evidence, not a deployment or player-acceptance
receipt. No gameplay records were changed during this research.

## Placement evidence

The strongest retrieved coordinate source is the
[TAKP NPC database](https://www.takproject.net/allaclone/npc.php?id=39138):
Master Yael39138 appears in group222206 (`hole_222206`), with a displayed
location in Y/X/Z order of733,210,-893. The retrieved HTML identifies spawn
row827006. It lists a seven-day respawn with six-hour variance and a separate
12-hour boot timer with12-hour variance. These are TAKP's recorded settings;
they are not evidence of Nightcap's previous spawn configuration. Its public
spawngroup detail endpoint could not be retrieved, so **the exact original
heading is not established**.

[PQDI39138](https://www.pqdi.cc/npc/39138) independently gives Y/X/Z733,210,-892.9.
It advertises different customized instance/open-world timers, so it corroborates
the coordinate rather than a timer to import. World coordinates to test are
therefore **X210,Y733,Z-892.9**, not negative coordinates and not X733,Y210.

The local Brewall20240109 map `hole_1.txt` line50 places its Master_Yael label
at mapX-260,mapY-720,Z0. Map X/Y negate world X/Y, yielding worldXY260,720.
The zero label height is not a floor elevation. This label identifies the same
general pit area but is less precise than the recorded spawn and must not be
treated as an exact NPC coordinate.

[Project1999](https://wiki.project1999.com/Master_Yael) gives approximate location
800,200, describes the bottom of the pit and records a three-day timer with an
eight-hour variance. This establishes a different emulator precedent, not proof
that TAKP's seven-day timer is wrong. Choosing three days would be an explicit
Nightcap restoration policy; do not call it a recovered original PEQ value.

No source above proves an exact heading. A heading selected to face the approach
must be labeled an authored facing decision and tested visually. Do not silently
copy the later Guardian's heading or assume two emulators use identical units.

## Existing room occupants and future era conflict

A fresh production SELECT through npc_types, spawnentry and spawn2 found:

| NPC / spawn | WorldX,Y,Z | Heading | Spawn era |
| --- | --- | --- | --- |
| Guardian of the Seal39115 /16074 |210.5,743.880005,-876.880005|259|min6 |
| Animated Construct39126 /16076 |190.130005,762.380005,-889.380005|260|min6 |
| Animated Construct39127 /16077 |231,763.130005,-889.380005|263.25|min6 |
| Fallen adventurer39098 /16042 |228.25,695,-905.130005|471.5|ungated |
| Fallen adventurer39099 /16043 |207,696,-907|507|ungated |
| Fallen adventurer39102 /16046 |160.880005,726.630005,-895.5|144|ungated |
| NPC39104 named `_` /16058 |179,716.380005,-905.75|428.5|ungated |
| Nortlav39148 /21885 |102,676,-905.200012|148|ungated |

Master Yael39138 has no corresponding spawnentry/spawn2 route. The recorded
Guardian point is near the historical Yael point and belongs to the later
expansion6 version of the encounter. Recommend an explicit **max_expansion5**
for restored Yael so future expansion6 activation preserves the existing
Guardian/construct encounter without placing both bosses in the same pit.
No existing NPC, spawn or custom objective needs to move or be replaced.

## Managed Hole must remain isolated

The implementation currently loads ordinary version0 spawn2 records into managed
Hole runs. `server-mods/code/zone/spawn2.cpp` calls `NightcapDungeon::PrivateSpawns`
after loading the base list. In `dungeon_service.cpp`, `PrivateSpawns` only clears
the base list for760/113/186 and filters it specially for48. Hole39 has no such
replacement. `SelectSpawn` then accepts ordinary NPCs unless they are duplicate
objective NPCs, explicit excluded NPCs, dead raid encounters, or otherwise gated.

Therefore **a normal public version0 Yael spawn would also enter managed Hole**
without another isolation guard. Existing `ExcludedNPCs` supports exact zone/NPC
exclusions after the managed-run check. Adding39/39138 there is a narrow option:
public zone handling returns before that exclusion, while managed Hole rejects
the added NPC. The generated declaration comes from `tools/dungeon_catalog.py`;
keep generator, catalog and compiled header consistent if using that option.
An equivalent explicit public-only selection guard also requires matching native
validation and deployment. A SQL-only version0 insertion is insufficient.

Preserve managed Irslak39162 at objective spawn15935, the five-objective catalog,
run rewards, completed/dead points, checkpoints and existing characters. Do not
add Yael to Bosses or nightcap_dungeon_spawns merely to restore public content.
Normal legacy nonmanaged instances require a separately explicit decision if
"public-only" is intended to exclude every nonzero instance, not just managed
Nightcap runs; `ExcludedNPCs` alone only governs managed runs.

## Native geometry verification

The runtime map exists at `/srv/nightcap/maps/base/hole.map`. Existing read-only
probe machinery is
`E:/EQ_Local_Dev/_worktrees/hate-density/tools/build_map_probe.py`; it extracts
the native Map loader/raycast code into an isolated executable, stubs only
diagnostic logging and reads JSON points/segments. It does not invoke a running
zone, database or NPC creation. Its old `/tmp` executable is absent in the
current runtime and must be rebuilt or supplied as a verified artifact.

Test the recorded point210,733,-892.9 with central and four offset rays, floor
height, NPC headroom and approach segments from the nearby lower floor points
207,696,-907 and179,716.38,-905.75. Record map/probe/source hashes. If geometry
requires adjustment, retain the exact historical candidate and describe the
chosen nearby point as adjusted placement rather than an original exact match.
Geometry and selection tests do not establish visual facing, combat navigation,
loot or owner gameplay acceptance. Preserve current no-death-touch behavior;
external sources listing Cazic Touch do not authorize restoring that mechanic.
