# Master Yael restoration — December 6, 2026

Installed and independently verified on LocalDev/test and production. Each runtime
has twelve workers using the paired native guard; the three spawn rows and protected
content passed verification. [Test receipt](local-verified.json) ·
[Production receipt](production-verified.json). Main is promoted; owner-visible
placement, combat and loot acceptance remain open.

The owner requested restoring Yael and his loot after confirming that his NPC
definition existed without a spawn. The separate expansion-unlock achievement
and quest-window tracking remain a proposed follow-up, not part of this release.

## Encounter and preserved content

Restore NPC39138 in public The Hole39/version0 with one dedicated spawn/group
9310000. Historically corroborated world XYZ is210,733,-892.9; authored heading256
faces south. SQL stores the exact float32 coordinates. Native map/navigation
checks establish ground, headroom, approach routes and line of sight, not visible
client placement or combat acceptance. See [placement](placement.json) and
[native evidence](native/README.md).

The spawn is active in expansion0–5. Guardian of the Seal begins at6 and its
existing placement/content is untouched. Respawn259200seconds with variance43200
matches current Nightcap Nagafen/Vox. Historical Yael timer sources disagree;
this is an explicit Nightcap restoration choice, not a claimed recovered timer.

The native selection guard excludes this exact NPC in Hole instances other than
public instance0, including legacy non-Keeper instances. Irslak and all Keeper
Grind/Raid objectives, encounters, rewards and saved-run behavior remain unchanged.
This is a three-line source addition, not a dungeon-catalog rewrite.

The six ordinary loot entries already exist and agree on both servers:
Earthshaker, Serpent's Tooth, Idol of the Underking, Loam Encrusted Robe, Brell's
Girdle and Fusible Earthen Ore. Preserve their current pools, global multiplier,
quality conversion and tuned stats. The existing15% Underfoot Sliver native hook
remains separate; adding it to SQL would duplicate the reward path. No loot,
item, spell, NPC-stat, death-touch, client or cache change is needed. Detailed
weights, observed rules and limitations: [loot review](loot-research.md).

## Validation and operations

tools/master_yael_capture.py takes read-only consistent public-content snapshots.
tools/master_yael.py generates guarded forward/inverse SQL; it never applies it.
Exactly three spawn rows are added. NPC/loot/custom rows are immutable guards.
Reserved-ID collisions, partial afterimages and timer/saved-state ownership fail
closed. Exact replay is a no-op only before activity; after activity reconcile
forward instead of clearing timers or restoring a database backup.

Real MariaDB rehearsals for both environments pass forward, exact replay,
inverse, loot drift, partial insertion and saved-state/timer rejection. The
fractional-coordinate regression specifically covers FLOAT storage rounding.
Seven compiler tests and four native lifecycle tests pass. Final native binaries
and operator receipts have their own explicit status under native/ and ops/.

Install the paired native guard before admitting players to the restored spawn.
Use a fresh release stage, zero-player maintenance, clean stop, full backup,
current preserved-state checks, exact SQL projection and independent post-start
verification. Never kill a single production worker, replay an uncertain
activation or restore an old player snapshot. Production installation is established
by the independent production receipt, separately from source/build/SQL tests.

## Exact in-game QA (owner acceptance remains open)

1. Enter the public Hole as an ordinary player. Confirm Yael is at the bottom
   chamber near in-game /loc733,210,-893, visibly grounded and targetable. Walk
   the approaches and pull him without walls, falling or stuck movement.
2. Defeat him with representative melee/hybrid and caster/pet builds using legal
   Classic gear/AAs. Record duration, minimum HP and resource use; confirm the
   server's existing no-death-touch behavior and normal eligible kill credit.
3. Check ordinary loot against the three existing pools. With the captured x4
   multiplier expect12 ordinary selections, including four ores; equipment
   quality can vary and duplicates are allowed. One kill does not establish a
   15% augment rate. Check any awarded Sliver's existing LORE/socket behavior.
4. Leave/re-enter after a kill. Verify persistence does not create an immediate
   duplicate or reset the timer. Do not speed-reset the production respawn.
5. Open fresh Keeper Grind and Raid Hole runs and resume an existing run. Yael
   must be absent; Irslak and all five original objectives retain their normal
   gates. Also verify a legacy private instance cannot inherit Yael.
6. In isolated era fixtures, verify Yael appears at0 and5, disappears at6, and
   the existing Guardian gate is unchanged. Do not change the live era to test.

Before an expansion unlock task becomes mandatory, later-era access to this
legacy objective needs its own design: an expansion6+ server must not strand a
new character behind a retired encounter. No such task/gate is activated here.

## Wiki impact

Classic raid augments, Dungeon modes and Recent changes describe the verified
production restoration and private-run exclusion. These source edits are not a
claim of public wiki publication. No numeric item/zone catalog, command or
achievement requirement changes; Home has no release digest. Existing item
values and custom content remain untouched. Separate public publication and
verification remain pending. Retain the historical source-review ledger backlog
rather than marking unrelated sources reviewed.
