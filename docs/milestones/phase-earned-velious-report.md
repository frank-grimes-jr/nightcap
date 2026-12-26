# Earned Velious

December 26, 2026. Source candidate for the regular world based on
`20590216c`. [Player route and installation](../velious/README.md) and
[decision record](../adr/0096-earned-velious.md). No release to main,
game installation, client change, website publication or owner acceptance
is recorded here. Leave the separate Single Class world unchanged.

## What changed

The Ancient Chronicler offers task 9841 to a level-60 character with a
persisted 9840 completion. Three dungeon bosses and one of two outdoor
dragons advance the native journal after acceptance. All four unlock Phara
Dar in public Veeshan's Peak. Defeat her, then hail the Chronicler. Personal
Raid credit works for the three dungeon bosses. No Raid completion is needed.
Grind kills and private Phara Dar copies do not count. The shared five-guardian
seal stays intact. No extra power reward or cap increase.
Both durable records and a server ceiling of at least 2 are required.

The [acquisition review](../velious/spells.md) covers 67 spells with
77 class assignments. Eight tunnel sellers gain 30 offers. Drops account
for 45 assignments and Wizard quests for two. The pinned catalog has no
expansion-2 AA ranks. Keep the 2,112 ranks across 574 families including
the existing free Armory exception. Preserve prior AA spend, class checks,
spellbooks, Kunark sustain, Peak guardians and Type 7 sources.

[Travel](../velious/travel.md) adds the ice crossing, tunnel routes and a
shared stock Kael distinct from the original foyer and private Compact.
[Exploration and dungeons](../velious/instances.md) add 19 discoveries,
six Keeper locations, 12 Raid and Grind journals and 21 objectives.
The Temple, Growth, Mischief and Sleeper's Tomb remain public. No shortcut
to Sleeper's Tomb. Original quests, faction checks, rewards and encounter
definitions remain in use. NPC health and abilities stay unchanged.

## Evidence

- The destination check covers 47 paired inputs. The Linux QA builder
  compiled 12 zone units and the shared world content service with the
  retained December 16 toolchain and a fresh 228-file overlay. The
  Windows progression fixture exercised the native credit and save logic.
  The [journal checks](../velious/journal.md) include 23 disposable
  database cases, persistence failures, 28 Perl dialogue assertions and
  181 seal checks. The previous five-activity task is rejected. The original
  Kunark task package stayed byte-identical. Native tests reject early
  credit, private copies, alternate spawns and premature hails.
- Disposable stock tests installed 30 offers over 1,957 existing rows,
  reversed to the original set and rejected five drift cases. The Keeper
  migration rejected expansion bypasses for Iceclad and Sleeper's Tomb,
  a missing objective, a late failure and a replay. Compared each original
  fixture NPC row after insertion and all six copies against the Keeper
  template except ID and surname. Checked 19 terrain hashes, 25 Keeper
  and crystal placements, and ten travel landings.
- The independent review found that default global-instance routing could
  send foyer users to the shared city. The shared resolver now requires an
  explicit request for 30113. Compiled tests cover the foyer, city, private
  run, revision mismatch and unrelated global routing. Kael SQL rejects
  virtual crossings, stale reservations and changed spawns. The 243 stock
  points and 965 joined entries retain two legacy exceptions, point 250501
  with group 0 and point 26532 referencing absent NPC 9999.
- Local inventory found 687 quest scripts across the 21 zone directories
  and 322 with hand-in handlers. This includes Coldain, faction armor and
  the two Wizard routes. Verify deployed spawns, quest loading, dialogue,
  hand-ins and awards in game. A file count cannot establish playability.
- Wiki review used the public Gilded Court base and the independent guide
  based on `d39121ac4`. Home, Features, Changes, Recent changes, progression,
  tunnel, class, travel, dungeon and waypoint guides point to the new route.
  Existing commands and item definitions need no edits. The guide built
  961 pages and passed 29 Python checks and search tests. The verifier
  supplied the expected line endings for two unchanged catalog fixtures
  during the run and restored them. Refresh live NPC and loot projections
  from the actual installed content before publishing.

## Open checks

LocalDev lacks the prior Kunark stock and expedition baseline. Verify the
actual target before applying any incremental SQL. Rebuild and link common,
world, zone and shared memory together, verify the paired scripts and
content, then test the connected client. Run the normal-account checklist
including two simultaneous Kael arrivals, the level-50 foyer, reconnects
and saved zone restoration. No linked server boot or gameplay balance
claim follows from object compilation. Wait for owner gameplay results
before any NPC health or ability changes.
