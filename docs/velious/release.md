# Earned Velious on the regular world

December 26, 2026. The owner requested “Merge Velious to main and deploy
to OVH so I can run in-game QA. Keep all NPC health and abilities unchanged.”
This approval is specific to the regular world. The [owner route](README.md)
and [Phara Dar checks](journal.md) remain open. No client update.

## Verified OVH release

Main `8f95c6420` is active on the regular world. The [release receipt](production.json)
records the exact image, executable, script, cache, SQL and backup hashes.
The gateway reopened at 2026-12-26T23:02:55.958114+00:00. Independent status at
2026-12-26T23:03:26.409176+00:00 confirmed 12 zones, all 15 expected native processes,
a healthy game, zero restarts and the original signed channel. The outage
began at zero players. The database, web and tunnel services stayed up.

The prior market checker expected expansion 1. It correctly stopped
reopening at the comparison when the game reported expansion 2. The
gateway stayed closed. The verification-only continuation
`verify_velious.py` checked the same launch, receipts and process identities,
the new era, unchanged multiplier 4 and price modifier 2.5, exactly 42
offers and all original offer checks. It reran preservation and health
checks before reopening. No SQL, rotation or game launch was replayed.
For read-only verification use `python -B finish.py verify` in the
private operator directory. Retain the original activation log, continuation
log and both operator hashes. Never use the prior Kunark market assertion
to validate Velious.

The server is on expansion 2 with both level ceilings at 60. Task 9841
has six activities. The tunnel has 1,987 fixed class offers. The six
additional Keeper choices and 19 crystals bring the totals to 39 and 119.
The new shared Kael reservation is 30113. The original five-guardian
seal and saved conditions remain in force.

All 67,804 pre-existing NPC definitions and the NPC spell, effect,
scaling and spell-definition tables matched the stopped state. No NPC
spell or equipped-loot filter changed membership at the era boundary.
The six added noncombat Keepers copy the service template apart from
identity and surname. Checked 49 protection groups, scoped content
changes, 8,561 saved rows before and 8,561 after
(0 expired) and one market rotation from 249
to 250. NPC health and abilities remain unchanged.

The title correction passed a production-content rehearsal and 11 failure
cases, including a full guarded inverse before simulated activity.
The 23 journal cases and ten combined journal/rules checks passed.
A fresh Linux build compiled 351 units and linked all three executables.
The prior login service passed its isolated self-test. The 13 staged scripts
passed syntax checks and 687 Perl assertions. The expansion, personal-era
and Kunark destination suites passed 43 tests. These results establish
deployment and preservation. Player acceptance, balance, connected
journal, merchant, faction, travel and encounter checks remain open.

The separate wiki source covers the player route, both Pathfinder titles,
the six Keeper locations and the acquisition table. The title ID correction
has no effect on the title text, command list or item definitions. Public
guide publication and a refresh of live loot and NPC projections are pending.

## Pairing

Start from the Gilded Court receipt at `20590216c` and the tested native
sources at `1d2f224ee`. Build common, world, shared_memory and the complete
zone including its Perl, Lua and command libraries. Preserve the hardened
loginserver, UCS, startup script and signed game 2026122601. Keep the
regular world short name Nightcap. The separate Single Class activation
pins the prior regular process lifetimes. Revalidate it before future use.

Pair the 13 reviewed scripts in their actual plugin and quest directories.
The installed regular Chronicler and multiclass plugin predate the staged
Single Class hooks. Apply only the Velious expansion prompt to that
Chronicler. Do not install the other world's hooks or change its database.
Preserve archived quest originals and record the deployed file hashes.

The production rehearsal rejected the draft's title 995503 and set 102.
They belong to the Trinket Hunter. The new SQL reserves 995701 and set
113 for the 19-destination Velious Pathfinder. The crystal selects sets
100, 101 and 113 explicitly. Check existing Reliquary and archaeology
titles, then confirm discovery grants the new suffix exactly once.

## Deployment and recovery

Use the private operators in `E:/EQ_Local_Dev/artifacts/velious-live-1226`.
Authenticate the current Gilded Court image, gateway and regular DB, archive
mount, runtime and channel, map and script hashes and target preimages.
Check that era 2 changes no NPC spell-list or equipment filters. Stage the
new image offline. Take the deployment locks, check zero players before
and after closing admission, stop the whole game and verify the stopped
database dump, caches and scripts. Preserve all existing NPC definitions,
spell lists, scaling data, player progress, market history and saved zones.

Require exact preimages for each write. Apply the 9841 task, fixed offers,
expedition and discovery content, shared Kael reservation and paired
scripts. Install the declarative rules and message last. Verify receipts,
worker binaries, cache hashes, original NPCs and abilities, expansion and
caps, saved Peak conditions, existing titles and the startup market epoch
before reopening. See the [component checks](README.md#staging-and-recovery).

Stop on drift. If any write was attempted, keep access closed and inspect
its intent and actual afterimage. Never replay a write from a lost response.
Before play only, use exact guarded inverses in reverse order for proven,
unreferenced additions, including the original reservation timestamp,
paired prior scripts and runtime. After activity preserve the current
journals, discoveries, instances, titles, player assets and receipts. Use
a compatible forward repair. Never restore a prior player snapshot.
