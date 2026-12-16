# Kunark earned progression and recovery · December 16, 2026

Private candidate only. Main and production were not changed. No wiki or
client release. Use the signed client pairing in [rehearsal.md](rehearsal.md).
Raw traces, database readbacks and local fingerprints stay in round25.

## Earned Classic unlock

Started a disposable Palwar copy as a non-GM at level 50 with original
equipment and the prior test credential removed. Used connected Hailstone
clients and offline fixture positioning between public encounters. The
Ancient Chronicler in East Commonlands assigned task 9840. All counters
were zero. No objective updates, NPC deaths or timers were injected.

| Zone | Kill | Spawn | Combat seconds | Additional clients |
|---|---|---:|---:|---|
| Solusek B | Lord Nagafen | 6461 | 408.6 | None |
| Permafrost | Lady Vox | 608 | 404.2 | Karnella killed a priest |
| The Hole | Master Yael | 9310000 | 235.6 | None |
| Plane of Hate | Innoruuk | 1996 | 311.0 | Karnella killed a Chosen |

Seloria also logged in during the assisted encounters. The second
support target was not found. Palwar died to adds after the first two
kills. Credit remained on subsequent logins. All four death messages
and task updates are in Palwar-{nag,vox,yael,inny}.log. The final hail
and persisted completed_tasks row (9840, activity -1) followed four
distinct completed counters. No duplicate credential after restart.
This proves kill credit and journal completion. It does not measure
unassisted traversal, leveling speed or the owner’s client.

## Production content rehearsal

Use cold_install.rehearse on a disposable, character-free schema only.
Validate the reviewed source pins first. Use a fresh batch connection for
each stage. The first nine-stage control in clean.md missed combat.py.
The resulting differences across its fields affected 133 item definitions,
eight elemental pet NPCs and all six dragons. It cannot serve as an
installation recipe. The correct order after pacing is combat, continuity,
vambraces and ladder, using their standard inputs. The combat step restores
the December 14 candidate parameters. No new difficulty adjustment.

A consistent read-only dump of 18 production content tables was imported
privately, plus empty local player schemas and the observed dormant VP pair.
The fixture used a synthetic private identity, expansion 1, caps 60 and
multiplier 4. No production account data. All ten stages and the two
saved-condition operations passed. Replaying under the per-stage guards
matched all 18 output checksums. Both candidate inventories have identical
combat fields and identical NPC table checksums. The six older private
jewelry click differences were deliberately kept at production values
(610147, 610150, 610215, 610338, 610364, 610366). Spells 44379 and
44380 agreed on name, cast time, recast and first effect. The private
realm had 225 cached VP rows. The install retained them separately after
verifying instance 0, no corpses and no VP timers. Production had none.

## Rollback after play

The ten-stage target ran on the stopped private copy with the production
content tables and the QA quest overlay. Swapped content separately from
player state. The Classic rehearsal used a matching copy of the four
declarative rules, both stock VP condition pairs and the five verified
original executables. No character capping, manual shared rule changes
or restoration of historical character tables. The QA quest overlay
remained in place. The copy was never advertised externally.

The seven postplay.py digests matched before and after the candidate
boot, across rollback and across the Classic boot. They cover four
characters, 168 book rows, 521 AA rows, 257 inventory slots, two task
completions, no active counters and nine faction rows. The previously
credited control logged in from VP during Classic. It returned to East
Commonlands at level 60 and retained 616,138,000 XP. Its seven inventory
serials changed on zone load. Substituting the seven original rows
reproduced the prior complete inventory digest. Only guid differed.
Serial values are assigned during inventory load (shareddb.cpp around
819 and item_instance.cpp). No within-character collisions were observed.
Six serials repeated across characters. Do not use guid alone for
cross-character reconciliation. The post-login digests matched through
reopening and both candidate cache hashes were identical after replay.

Production and closed private spell caches matched. The 436,691,360-byte
Classic items files differed at byte offset 436,691,356 only. The first
uint32 declares 436,691,352 data bytes starting at offset 4. The four
trailing bytes fall outside that region (common/memory_mapped_file.h,
fixed_memory_hash_set.h and shared_memory/items.cpp). Preserve the
exact original production file for rollback. Do not ship QA cache files.

These tests cover reversal after Classic progression. They do not authorize
removing earned Kunark items, quests or occupied sockets. Preserve post-play
state, close admission and reconcile any such references before rolling back
content. The private staging API deliberately refuses populated schemas.

## Connected VP on the production-derived copy

Virella was a separate level-60 benchmark with a prior synthetic
credential. Palwar did not receive levels or VP gear. Door 135 admitted
Virella from Skyfire without a key (Virella-keyless2.log). The first
client lacked the door command. The paired gate probe recorded the
zone transition. Clicking 56 before the kills produced the seal message.

The private Hailstone harness did not reproduce the signed DLL's
secondary caster support. Warrior-first denied spell levels. A private
held-Cleric projection then failed the mana control. Exclude those setup
runs. All five credited kills used Cleric / Warrior / Monk, the same
3,402 paid points as round23 firstscore23-ranks.json, 809 database
ranks across 156 lines plus the separate zero-cost Item Attunement
in the source plan. Level-60 trained skill fixtures, self-buffs, heals
and Monk attacks. No VP loot used. The setup used offline positioning
between fights, disconnects and camps. No changes to boss health, AI,
respawn timers or kill credit. Same public instance 0 on the isolated
realm throughout the guardian series.

| Guardian | Final recorded pull | First observed HP | Seconds to kill | Ascended pieces |
|---|---|---:|---:|---:|
| Silverwing | r2 | 20% | 77.0 | 12 |
| Druushk | r2 | 23% | 118.8 | 12 |
| Xygoz | r1 | 100% | 438.5 | 12 |
| Nexona | c3 | 13% | 60.5 | 20 |
| Hoshkar | c5 | 49% | 191.6 | 20 |

Each row comes from Virella-<guardian><pull>.log and the corresponding
.state. The final pulls occurred after 3, 1, 0, 7 and 4 failed combat
pulls respectively. The initial stopped Silverwing autoattack control
is excluded. Nexona and Hoshkar were followed by deaths to adds.
Damage persisted across attempts. Only Xygoz demonstrated a complete
single-pull kill. The 20-piece set is an upper-bound stress fixture.
Do not use these results as proof of an uninterrupted or self-geared run.

The later Virella-proofseal.log captured both doors closed, the actual
click on 56, then both doors open. The five distinct guardian timers
were simultaneously active, with no Phara Dar timer. This verifies
the entry condition after reconnecting. No Phara Dar kill was required.

## Occupied socket and access rollback

After reopening, the same Palwar character logged into Firiona Vie,
zone 84 (expansion 1 without bypass) at level 50. Client history and
the stored row still showed 9840 complete. Positioning was offline,
so this confirms access on login and does not establish a travel route.

The VP benchmark occupied socket three on 604565 with 963221. The
Classic definitions have neither this socket nor the trophy. A direct
content reversal would break this inventory. postplay.removal_risks
found one affected row. It checks ten stores, the 15 new reward IDs,
376 sockets and the epic task range against the private comparison
schema. This is a partial diagnostic, with no live write capability.
The separate one-row recovery experiment retained an exact copy,
refused a duplicate and verified a logically identical row on restore.
It does not cover intervening trades, duplication, character deletion,
quest ownership, faction rewards or all post-launch data changes.

For recovery with Kunark rewards present, keep admissions closed and
retain the post-play data. The private containment rehearsal switched
only the rule table to the validated Classic subset. No outside network,
ports or client relay. The content, VP pair and matching binaries were
kept together. After boot under 0/50/50 and return to 1/60/60 the
four character summaries, 177 book rows, 675 AA rows, 274 inventory
rows, two credential rows, empty activities and 13 faction rows matched.
The five kill timers and original XP survived, including 619684429 on
the level-60 fixture. The two candidate cache digests matched after
reopening. This allows closed maintenance with forward recovery.
It does not validate reopening Classic to players with Kunark inventory.

Production stays at 0/50/50. No promotion, public wiki change or owner
acceptance. The existing global policy rejects 1/60. Full production
installation and the signed client still require a separate release
review. The full earned one-character leveling and VP run is unverified.

## Final checks

The final read-only check matched the original five production binary
and two cache hashes. Expansion 0, level 50 and XP cap 50 remained set.
Removed the four disposable containers and their volumes. Verified the
private network was empty, the original private pair remained stopped
and the temporary builder was stopped again. The release policy, live
client and player-facing wiki are unchanged.
