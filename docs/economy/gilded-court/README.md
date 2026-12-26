# The Gilded Court

**Live for owner QA on December 26.** Signed game 2026122601 and the
paired server are active. Map sales are open. Connected gameplay and
balance acceptance remain pending. See the [release and recovery record](../treasure-maps/release.md).

![Blender preview of the ten specialists and the treasure court](court.png)

The preview uses the same prop triangles, colors and relative placements as
the candidate. The people, stone surround, lights and metallic finish are
illustrative. The original client uses a palette texture and zone lighting.

## Walkthrough

Continue south from the east traders in East Commonlands, version 0. Two
emerald standards mark the approach. Follow the carpet to /loc -1798, -53,
3.75 (Y, X, Z). The central path stays open. Eight open chests, six bullion
displays, two standards, a runner and the gold seal use 18 static door records.

| NPCs | Roles in order |
|---|---|
| Tessa Farcoin, Orik Brightmail, Neris Lapis | Treasure Hunter, Quartermaster, Jeweler |
| Vael Orris, Sabine Orvel, Ithiel Vellum, Pim Fineprint | Artificer, Collector, Court Chronicler, Archivist |
| Marro Keystone, Brynn Silkrein, Hob Saffron | Guildmaster, Stablemaster, Provisioner |

Hail Tessa for [treasure maps](../treasure-maps/README.md). Her script requires
the matching zone binary, map ledger and guardians. The installation starts with sales closed. The live switch is on.
The other nine specialists provide dialogue and directions. All ten return
hand-ins and carry no merchant stock. The existing Chronicler, Keeper,
banking and tradeskills remain separate.

## Offline verification

Run from tools with Python 3.12, using -B. Run gilded_court.py to regenerate
the ten ecommons Perl scripts. Run tests/test_gilded_court.py -v and
python -B -m unittest discover -s tests -p test_classic_model_pfs.py -v.
Blender 5.2 can regenerate court.png with -b --factory-startup -P render_gilded_court.py.

* Five court tests and three PFS tests passed. Embedded Perl 5.24 mocked all
  ten greetings, directory links and hand-in returns. Verify the actual zone API.
* 6,225 terrain samples on the local ecommons.map and eight existing walker
  routes passed. The October 13 scene supplies historical furniture and actor
  positions. Fresh geometry, line of sight and target occupancy remain open.
* A disposable offline MariaDB 10.11 bootstrap used the captured EC table
  definitions. Install, reinstall after rollback, versioned door collision,
  replay, changed-name and saved-state rejection passed. Sample existing
  service and fire rows survived. No live preimages were used for installation.
* gilded_archive.build takes bytes of the pinned ecommons_obj.s3d. It adds
  five original actor definitions and a palette bitmap in memory. Existing
  fragments, actor names and all unrelated archive entries are preserved.
  The 8 KiB reader passed. The signed archive SHA-256 is
  0d129a329ec6283e50b8080b7c6c7e8a8fb4a3d340fe28991b3f1e2a8ccc7c4a.
  Test all 36,360 placed triangles in native RoF2 for alignment, palette,
  collision, visibility, frame time, clickable props and nameplate occlusion.

## Package for QA

December 26 promotion to main and production QA was authorized. Activation
and gameplay acceptance remain separate. The isolated build excludes the
unrelated AA Paths changes. Set NIGHTCAP_TEST_ASSETS to the original dev
root if testing from a clean checkout. The Go packager requires the reviewed
ecommons_obj.s3d and rejects a different digest before signing. The asset
generator accepts the original archive or the identical reviewed result.
Keep the generated archive private and outside Git.

Signed game 2026122601 adds ecommons_obj.s3d to the 151 retained files.
Keep the [patch history](../../../eq-launcher/patch-notes.json) with the
signed package. On any correction verify both current channels and use a
higher release number. Check every asset against the active inventory.

## Release and recovery

1. Verify current EC geometry, nearby actors, active paths, quests, door
   namespace, schema, backups and headroom on the intended target. Check
   NPC, group and spawn IDs 999840–999849, door rows 999840–999857 and
   zone door IDs 220–237 across versions. Abort on drift or competing work.
2. Stage the archive in a clean client build outside both client trees.
   Verify native loading and entry into EC, then exit, re-enter and check
   adjacent markets. Pair with a reviewed signed game release, launcher notes
   and required minimum launcher before enabling the new models on a server.
3. During authorized maintenance with zones stopped, capture privately via
   content_patch.capture(query, gilded_migration.SCOPES) before and immediately
   after install. Review python -B gilded_migration.py preview output first.
   Pair the ten scripts with the guarded transaction. Confirm 10 new NPCs,
   10 groups, 10 entries, 10 spawns and 18 decorations, with all old rows
   intact. Reconcile uncertain results by inspection. Never retry blindly.
4. Pause Tessa's sales and settle all maps before removing the court. The
   rollback rejects a partial map schema, open sales or unclaimed maps.
   For recovery use gilded_migration.py rollback with the verified, complete
   original post-install JSON. It rejects scoped drift including saved states.
   If new caches exist, stop for separate scoped backup and reviewed removal
   of only owned non-corpse instance-zero states. Preserve all corpses,
   progress and other actors. Remove only matching scripts after rollback.
   Client recovery requires a higher signed generation.
5. Verify the walk from the market, ten hails, inspection of all props,
   hand-in returns with disposable inventory, campfire, workshop, routes,
   bankers and existing trader interactions. No player QA recorded.

## Player documentation

The [published guide](https://wiki.nightcapgame.org/tunnel.html#gilded-court)
covers directions, prices, commands and claims. Only Tessa sells a service.
Keep the guardians out of ordinary loot tables. Refresh the separate NPC
directory preview from installed data before publishing that preview.
