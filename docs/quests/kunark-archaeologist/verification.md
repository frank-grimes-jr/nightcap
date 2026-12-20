# Archaeologist verification, December 20, 2026

The candidate used main 107512d42. Before staging, the running game was checked
read-only. The preflight found all 44 source templates, no occupied content
IDs or incompatible loot owners, all stock item inputs, the personal-era
plugin, no matching numeric script overrides, and no existing claim on
title set 112. These observations precede installation.

## Coverage

- 42 hand-in steps across ten routes resolve to 41 distinct exchanges.
  Dajrool accepts a bracer once per physical journal. Five combinations
  have explicit bag IDs, no skill requirement, guaranteed success and
  container replacement. Recipe flag quest=0 matters because the server
  suppresses normal recipe output when quest=1.
- 114 item IDs cover 42 stock rows and 72 additions. 67 hunted inputs have
  99 sources. Preserve 17 stock sources, add 36 rows to 23 existing loot
  tables and 46 to the dedicated tables of 30 new enemies. New entries
  keep the ordinary roll policy. Rates are raw per-roll percentages. They
  do not predict guaranteed drops or the duration of a playthrough.
- New goblin page and canine sources exclude templates shared with Droga.
  Both Stone Caller scrolls and the black ore use a dedicated Hole enemy.
  The Lamenting Spirit provides golden silk. These isolate the drops from
  unrelated elementals. Existing Kedge mermaid spawns are unchanged.
- All 50 new homes passed floor, clearance and anchor visibility screening
  on QA copies of the LocalDev maps. The 250 floor samples found a maximum
  spread of 0.84 units. Verify approach paths, NPC appearance and combat
  in game. See [world data](../../../config/kunark-archaeologist/world.json).
- 21 focused Python checks passed. The staged Perl handlers passed 1,133
  simulated assertions across two full completions, rejects, disabled
  access, title retry, exact items, quality variants and firsts. DBI/SQLite
  represents the receipt API. Native client calls are test doubles.
- Regression checks passed for the 90 existing Kunark earned trades using
  copies of the deployed quest scripts, plus 217 waypoint, travel and epic
  assertions. Pass the installed quest root to `kunark_earned.t`.
- Two isolated MariaDB forward/verify/inverse cycles passed. Confirmed
  rejection of collisions, partial-write faults, replay, drift and active
  receipts. Twenty synthetic character completions produced ten firsts.
  The before and after digest of the twelve affected content tables was
  `ec6ab6b0522e5f3389525320a1cd854f00afa8e59c18fa4a662fe3e131fd0408`.
  Empty control schema is retained. The database plan revision was
  `2bc28cbc2cad1e68ef65b9a41c69343ab6b498cf979c3b5cf34cd3f906744a3c`.
- [Guide and website checks](wiki.md) are separate from gameplay checks.

## Main and production

Owner approved main and OVH for live QA. Main 75767aa02 has the feature
tree from 8625516d3 and preserves the previous main history. A new build
from the merge and test dd98eb2ce reproduced manifest SHA-256
`4123ff9d360b5ffbb00973ab6b076083e23cdd7ce6d923248a6ed8012cb1cc4b`.
The focused checks and isolated migration rehearsal passed again.

The private release is `kunark-archaeologist-20261220-v3` under
`/opt/nightcap/releases`. Its operator SHA-256 is
`a7dafeb8773562dbf7f7d9acb9d4036945ccfcfede7c3f623bfe4a10f53be8f8`. V1 stopped at the
Perl preflight because the combined test omitted event globals. V2 declares
those variables in the harness. V3 allows closing the gateway with the
sole owner connection after explicit approval. All three stages contain the
same gameplay files.
OVH passed 220 read-only content guards. Its Perl interpreter loaded both
plugins and decoded 20 contacts. The native host loads plugins and individual
numeric scripts separately. An interpreter check cannot exercise an in-game
trade. The personal era plugin matched the Git source after LF normalization.

The installed Nightcap client contains the 13 equipment models, 45 populated
icon cells and eight spell IDs referenced by the 72 new rows. All 50 new
NPC races have zone precedents. Verify the specific appearance combinations
of Drethall, Nastiria Kithlan, Nadira, Lady Ixtariz and A Spectral Soldier
first. Check the other models, clicks and effects in the client too.
The [saved-zone loader](../../../server-mods/code/zone/zone_save_state.cpp)
adds absent spawn IDs when restoring a population. Preserve prior rolls,
corpses, timers and instance state. Avoid deleting zone saves.

The [production receipt](production.json) records the stopped backup, installed
rows, worker hashes, market and cache comparison. The release confirmed an open gateway at
2026-12-20 16:14:42 UTC. The game image and signed client 2026121906 stayed in place.
Reconnect with the current client. Existing spawns keep their rolled loot.
New rolls use the updated tables. Player and balance acceptance remain open.

The owner authorized disconnecting their sole session. The release
closed the gateway and confirmed zero players before stopping the game.
The supervised restart followed a 125-second login drain
and a verified 70,774,254-byte stopped backup. The operator backed
up the scripts, caches and client channel. It verified the SQL afterimage
and 22 installed scripts. All 324,816 prior cached items were byte-identical.
The only additions were the 72 new item IDs. The 46 protected signatures
matched. Of 6,852 saved spawns, 6,728 were retained and
124 expired under the normal seven-day rule in zone 63. Market epoch
192 advanced to 193. A separate query matched all 50 NPCs to spawn
points across 15 zones, the five enabled no-fail recipes, all 82 new
loot entries and suffix 995700 in set 112. The post-open check found
no matching quest load errors across 15 current server log files.
The 12 zone workers, world, UCS and loginserver passed executable checks.
After the first market tick, the error scan and restart count were clear.
Database, web and tunnel stayed up. The admission and worker recheck passed.
Preserve the activation directory and its receipts. Never replay this operator
or restore a prior inventory snapshot. Repair forward after opening.

## Still open

Complete the [manual checklist](README.md) including faction, charm-free
access, spell and proc balance, click charges, native cursor returns, world
broadcast, simultaneous claim attempts, visibility and suffix selection.
Do not manufacture a server first or grant a test item on production.
The guide has separate publication approval requirements.
