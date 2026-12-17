# Earned Kunark release, December 17

The release destination supersedes the December 16 hold on source
promotion. The owner is taking over gameplay. The signed private client
entered East Commonlands, accepted Road to Kunark and traveled with
Merrin to Everfrost. The last verified quest counters were zero.
No private character data transfers to production.

Run rehearsal.py and tools/personal_era_policy.py --check --era 1
--max-level 60. Keep the Classic starter merchant stock. The separate
class roster and task control access. Preserve 12 production workers and
the signed 2026121201 client. Use the verified dungeon catalog and
world, zone and shared_memory together. See earned-run.md for all ten
content stages, both VP condition pairs and forward recovery. Run
cold_install only on disposable content. Require validated production
deltas and stopped backups before installation. No player-facing wiki
release until deployment is verified.

## Verified production installation

GitHub dev, test and main advanced in order to 877dee66b. The 31 automated
tests passed. The 18 production content tables were copied without player
data to a disposable schema. The guarded ten-stage content result and VP
saved pair matched through two forward and inverse passes. A third pass
tested the declarative rule and MOTD integration and update limited to the
two zone key fields. The raw zone export checksum differed. All 99 field
values across 618 rows matched using the SQL representation.

The isolated build's three binaries matched rehearsal.md. The regenerated
personal policy header changed only its digest comment. The retained
dungeon catalog matched the 223-spawn mapping. Login and UCS stayed on
the December 12 image base. The signed client stays at 2026121201.

Production release earned-kunark-20261217-v1 closed admissions at zero
players, stopped the game and verified the database backup and original
cache copies. Both VP condition pairs now select original VP. Checked
45 quest and plugin paths including 14 earned scripts, all 16 epic tasks
and The Road to Kunark. The server reported expansion 1 with caps 60 and
zero completions. All seven postplay.py digests matched the stopped state.
After reopening, verified the game healthy with zero restarts, gateway
running and 12 zone workers. Image and cache SHA-256 values follow.

- Image b523b041ae8b66b2302ad882dafbc7543a06d9d0b6b99d7e6668a305552f7954
- Items 29f92cf94df7b9f8bef9fa6e6d2d7ad00dc0635527f4e6ad61a8b4513bb36cd3
- Spells b3f795a4fd8ecd24af6c72a7f510c3c72520e00984a3c5cf66a70b04bb5a14c3

Keep stopped backups and release receipts private. After play, use closed
maintenance with forward recovery. Preserve earned inventory, tasks, XP
and matching definitions. Do not restore an earlier character snapshot.
LocalDev and the isolated client were not switched. The wiki sources for
personal progression, Features and Recent changes reflect the opening.
Wiki review still reports older catalog drift. No public wiki publication.
Reconcile affected items, zones and loot before publishing.

## Owner QA

1. Verify a character without task 9840 stays at 50 and cannot enter
   Kunark. On Palwar, hail the Ancient Chronicler in East Commonlands.
   Check all four journal counters for Nagafen, Vox, Yael and either
   Innoruuk or Cazic-Thule. Return and hail, then relog.
2. Verify access through Merrin or the available rings, normal XP above
   50, spells, disciplines and held-class access through 60. Check an
   unearned character again. Verify epic hand-ins and resurrection.
3. Check class armor, earned upgrades and original Veeshan's Peak via
   Skyfire door 135. Verify the five guardian kills before doors 56
   and 57 and Phara Dar. Test secondary-caster mana separately.
