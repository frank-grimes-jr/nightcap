# Gilded Court spacing and travel study

December 26, 2026. The owner approved the graphics in `d077b428f`.
Placement, native client QA and publication remain open. The two proposals
are offline studies. No client package, quest, server or database changes.

## Recommendation

Leave one unmistakable entrance in East Commonlands and put the ten
specialists in a shared Court on the central Nexus platform, separate
from the public Nexus. Players on each world would meet each other there.
Keep the tunnel layout as the lower-friction option for a quick map errand.
It buys almost the same spacing without two zone loads.

| Layout | Closest pair | Nearest display edge | Props |
| --- | ---: | ---: | ---: |
| Existing positions | 14 ft | 2.47 ft | 18 |
| Wider tunnel | 20 ft | 9.99 ft | 8 |
| Separate Nexus Court | 20.25 ft | 10.59 ft | 9 inside, 4 in EC |

In the wider tunnel, Tessa stays at her current spot. Stagger the other
nine around the runner, move the standards out of the sightline and remove
six chests and four bullion displays.

For the Nexus route, put one chest at EC /loc −1780, −53 between two
standards. A short runner marks it from the market. Clicking it would
only travel. Arrive inside at /loc 37, −5 looking south toward the seal,
with Tessa facing the player on the left at /loc 26, −16, about 15.6 ft
away. The matching chest at /loc 49, 0 behind the player would return
them to /loc −1762, −53 facing north, 18 ft clear of the EC chest center.
Each side has one chest. No fee, sale or automatic trigger on arrival.

## Evidence and limits

The [layout coordinates](spacing.json) use server X, Y offsets relative
to each center. Add both center components before reversing the order
for /loc. Heights are floor planes. Spawn offsets, player Z and native
headings require testing in game. Rotation uses the Blender preview
frame with the X axis reversed relative to server X. Never apply this
file as a migration.

* Read-only checks matched the ten specialists and 18 decorations in
  both live worlds to the coordinates in `tools/gilded_court.py`. Tessa is
  at EC /loc −1788, −82, 3.75. Both worlds had sales enabled at inspection.
* Pair distances use horizontal centers. Display clearance is the minimum
  from any specialist center to a convex outline of transformed model
  vertices from `tools/gilded_models.py`. Rugs are excluded. These are
  visual spacing measurements. They do not establish interaction hitboxes.
* Local EC and Nexus server maps supported all sampled positions and
  lower vertices. The wider tunnel, entrance and Nexus layouts had
  2,008, 801 and 2,393 lower vertex samples respectively. Five approach,
  return and center-line floor probes passed at half-foot intervals.
  Test live movement, NPC headings, nameplates, other players and pets
  from short and tall races before accepting a layout.
* Private local review in `E:/EQ_Local_Dev/artifacts/court-spacing-1226/`
  includes `index.html`, `plans.py`, `floor.py`, `verify.py`, `build_views.py`
  and `test.cjs`. Blender uses local Lantern terrain and approved meshes.
  Lighting, nameplates and scale figures are illustrative. The browser
  test exercises the two-way preview, ten labels and all seven views at
  desktop and phone widths. No native zone transfer has been exercised.

## If the chest route is selected

The public Nexus (152, version 0) is Luclin-gated on both worlds. Both
databases have 38 spawn records, 16 zone points and two doors to Plane
of Knowledge there. Do not change the public expansion gate or point
an ordinary tunnel door at the public safe point.

1. Reserve an isolated version and shared room per world. Scope admission
   to the Court and its intended entry. Check `zone/zoning.cpp` and native
   door handling. Keep public spawns, port scripts, zone points including
   all-version entries, PoK books, binds and cross-zone shortcuts out.
   Test double clicks, denial, disconnects, camp, expiry, worker restart
   and safe return to EC. Verify the real chest can receive clicks.
2. `server-mods/code/zone/treasure.inc` currently restricts `AtTessa` to
   public EC. Update seller authorization and the hardcoded map directions
   together. Keep proximity, line of sight, quotes, receipts, recovery
   and the public field claim path. Test outstanding paid maps on each
   world, purchases, full bags and duplicate claims. The other nine
   specialists remain conversational.
3. Pair the native checks with scoped placement, all ten numeric quests
   and a verified client archive. The approved EC props require five EC
   material dependencies in addition to the new textures. Verify their
   inclusion in the Nexus object archive and preserve unrelated assets.
   Use a new signed game generation and verify a full exit and launcher
   Play on both worlds. Capture scoped state before movement and rehearse
   rollback without resetting paid maps or player history.

## Wiki impact

The wiki drift check was clean on guide 68c5b59de and main c0aeeddca.
The feature comparison flagged the unpublished art, tooling, launcher
pin and review documents. The published directions still describe the
running game. No change
to current guide content, Features, commands, item or zone catalogs,
Recent Changes or public release labels for an offline comparison.
If selected and deployed, update tunnel directions, treasure help,
zone and NPC listings, Changes and the dated log with the actual route.
