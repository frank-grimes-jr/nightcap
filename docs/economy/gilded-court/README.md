# The Gilded Court

**Revised graphics approved, December 26, 2026.** Game 2026122601 introduced
the [live Court and treasure maps](../treasure-maps/release.md). Player
feedback called out the flat, bright palette. This branch replaces the
five decorative models and their UVs. The owner approved the revised graphics
in d077b428f. Signed publication and native visual acceptance are open.
The [spacing and chest route study](spacing.md) leaves the ten specialists,
journal and live locations unchanged.

![Emerald standards and the woven runner approaching the compass seal](court.png)

Blender 5.2 rendered the actual Lantern 0.1.7 exports of the new archive and
the EC tunnel. The cameras use fixed review lights. The scene omits NPCs
and unrelated dynamic objects. Inspect the [sources, hashes and per-material
triangle counts](../../../assets/gilded-court/materials.json).

## Material choices

EC already contains the wood and iron used on its furniture and fittings.
The new material chains name five existing archive members. The chest and
plinth use `post`, `bedwood` and `counterfrnt` for boards and inset panels.
`burnmetal` and `nerbraz` supply the dark sockets, bases and vessels. These
members have BMP filenames and DDS content. Lantern handles their orientation.
The tunnel floor and walls still use `canwall1`.

Freeport chest panels informed the narrow brass rims and wood grain.
Its worn rugs informed the stepped motifs, flowering border and contrast
of the red runner. Qeynos cloth proportions and Solusek's mottled gold
informed the standards and bullion. Three original ImageGen paintings
provided four square panels and two trim sheets. The Windows bitmap encoder
converted those regions to six 512 × 512 indexed BMPs. The checked-in BMPs
are the build inputs. All extracted EQ references stay local.

* `ncgwing` spans the folded cloth. `ncgloom` repeats the central motif
  three times, with a border at each end.
* `ncgrose` follows concentric rings around the compass and raised stone.
* `ncgtrim` supplies scrolls, studs, keyplates, emeralds and lion pulls.
* `ncgmint` wraps the coin heaps and individual faces. `ncgcast` adds
  milled edges, hallmarks and the shadow along each ingot.

At heading zero, the first horizontal WLD coordinate runs north. Keep
the runner along that axis. The seal sits 3.65 feet behind its pivot so
its feet clear the trays. All 18 doors keep their IDs, coordinates, size
and heading. No placement migration or server restart for this art change.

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
Use the exported mesh and material paths below to reproduce the preview.

* The original five court tests and three PFS tests passed. Embedded Perl 5.24 mocked all
  ten greetings, directory links and hand-in returns. Verify the actual zone API.
* 6,308 terrain samples on the local ecommons.map and eight existing walker
  routes passed. The October 13 scene supplies historical furniture and actor
  positions. Fresh geometry, line of sight and target occupancy remain open.
* A disposable offline MariaDB 10.11 bootstrap used the captured EC table
  definitions. Install, reinstall after rollback, versioned door collision,
  replay, changed-name and saved-state rejection passed. Sample existing
  service and fire rows survived. No live preimages were used for installation.
* The revised archive has 27,916 placed triangles, down from 36,360.
  The new tests check per-face UVs, group counts, non-solid flags, actor
  material chains, texture detail, the runner axis and tray clearance.
  All seven Court and three PFS tests passed, including the 8 KiB reader.
  The Go package, installer, manifest and preflight suites passed.

To reproduce, run from tools with NIGHTCAP_TEST_ASSETS set to the original
workspace. Set NIGHTCAP_GILDED_PREVIOUS to a private copy of the signed
2026122601 object archive for the upgrade comparison. Both original
inputs produced the same 3,256,993-byte file. In a separate study folder
stage the generated object archive alongside copies of ecommons.s3d
and the zone's EFF files. Run LanternExtractor 0.1.7 with format 0 on
ecommons and ecommons_obj. Keep generated files out of both client trees.

```text
python -B tests/verify_gilded_lantern.py <study>/Exports/ecommons/Objects
blender -b --factory-startup -P render_gilded_court.py -- <study>/Exports/ecommons <output> --width 1536 --views court approach crest coffer entry mint
```

The independent export check matched every face, position, UV and bitmap.
Reopening the Blender study verified 18 placements and 13 linked images,
including two terrain textures. Retain the local export beside the study.

## Package for QA

The new archive SHA-256 is
`e8ad0c5270b6a03c07eaf9829899a01128141e3d3163dc9a6951706b6f21aa34`.
The packager and builder pins must move together. The builder accepts
only stock, the previous signed Court or this exact candidate. It verifies
the recovered stock WLD before replacing the old palette. Keep the archive
private. The previous release approval covers the original package only.

Before publishing, compare both current signed channels and preserve all
later client work including Single Class. Assign a higher game release,
append the correction at the top of the [patch history](../../../eq-launcher/patch-notes.json)
and sign the complete retained inventory. Proposed fix text follows.

> The Gilded Court now has carved chests, woven griffin standards, stamped
> gold bars and a compass seal in the East Commonlands tunnel.

Fully exit EQ and use launcher Play. Approach from the east traders and
walk the runner in both directions. Check the seal faces the entrance, cloth
and keyholes are upright, coins sit on the ground and all 18 displays load
without shimmer or missing textures. Check nameplates, interactions,
frame time, Tessa's hail and both adjacent trader rows. Rezone and relog.
Repeat on both worlds where the Court is present. Visual recovery needs a
higher signed correction preserving the active client inventory.

## Original server installation and recovery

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

The verified guide source at 68c5b59de still gives the correct directions,
emerald standards, prices, command names and restrictions. No feature,
item, zone or gameplay guide change. At publication add a dated visual fix
to Recent Changes. No wiki update has shipped for the proposed art.

The [published guide](https://wiki.nightcapgame.org/tunnel.html#gilded-court)
covers directions, prices, commands and claims. Only Tessa sells a service.
Keep the guardians out of ordinary loot tables. Refresh the separate NPC
directory preview from installed data before publishing that preview.
