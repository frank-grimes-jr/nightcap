# Winged Helm of the Dawn, December 19, 2026

**Private Classic client 2026121904.** The owner requested white feathers
and more visible face after seeing the [closed mask](dawn-mask.md).
Public build 2026121903 still carries that mask. The server continues to
select head material 90 for Paladin item 990500. No changes to the Ascended
stats, class restrictions, quest, NPC, characters or server processes.

![Male Half Elf, decoded Classic head](../../assets/winged-helmet/white-wings-half-elf-front.png)

[Three-quarter view](../../assets/winged-helmet/white-wings-half-elf-side.png) ·
[Unity Half Elf](../../assets/winged-helmet/white-wings-unity.png) ·
[High Elf](../../assets/winged-helmet/white-wings-high-elf.png) ·
[24 Classic fits](../../assets/winged-helmet/classic-24-white-wings.png)

These Blender and Unity previews use the default Classic textures from the packaged
heads. Actual character faces and in-game lighting can differ. A gold
bridge and two arches frame the eyes. The flared silver cheek plates leave
the nose, mouth and chin visible. The ten white feathers on each side taper
inward. Based on the new reference, the tips rise 0.549 model units above
the brow, between the original 0.837 and closed mask 0.397. The snug fit
is retained. Individual brow clearance and tucked ear, hair and beard tips
apply only to HE90. This covers both models for races 1 through 12.

## Wear checks

1. Exit the game. Launch
   `E:/EQ_Local_Dev/artifacts/dawn-white-wings-20261219/local-qa/nightcap-launcher-qa.exe`.
   Confirm the paired sibling client, build 2026121904, Classic models and
   helm visibility. This copy connects to LocalDev on 127.0.0.1:5998.
   Return to the ordinary launcher to see the public appearance.
2. Inspect Camil Silvermist in East Commonlands near X -275, Y -1693.
   Check the High Elf brow, temples, feather color and collar from front,
   profile and rear at normal playing distance and close up.
3. Wear 990500 on a Half Elf with Paladin. Check the character window
   and third person. Confirm two white feather fans, brows clear of the
   eyes, visible skin down to the chin and no clipping or flicker while
   turning, sitting, running, casting and fighting. Palwar is on the live
   server. Repeat on Palwar after an approved public update. No player
   data was copied to LocalDev.
4. Toggle helm display, unequip, compare an ordinary helmet, then re-equip
   and zone. Check normal face restoration, robe compatibility and alternate
   head 91. Include both Half Elf models, Dwarf and Gnome eyes, Ogre and
   Troll clearance, then the remaining Classic fits. Record model, pose,
   client version and screenshots for defects.

## Reproduction and evidence

- The editable Blender source, FBX and exported mesh are listed in the
  [candidate inventory](../../assets/winged-helmet/candidate.json).
  `tools/build_winged_helmet_blender.py` creates the geometry and
  `tools/export_winged_helmet_blender.py` exports it. WLD and Blender
  use bottom-origin V. Flipping V in both exporter and preview masked
  a dark sample in the actual bitmap. The regression test samples the
  packed feather coordinates against the existing `humch0301.bmp`.
- Run `python tools/fit_winged_helmet_release.py --reference STOCK --installed MANAGED --output NEW`
  with a read-only stock source, a 2026121903 managed copy and a new output
  directory. The stock rebuild hashes and managed output hashes are distinct.
  The [installed comparison](white-wings-verification.json) checks 151 files.
  149 match byte for byte. Only 24 HE90 mesh records in `global_chr.s3d`
  and two duplicate Barbarians in `global4_chr.s3d` change. Every other
  fragment and bitmap is preserved. The shell has 3,450 triangles before
  adding the actor face. All heads stay below 4,096 and bind to the head.
- Run `blender -b --factory-startup -P tools/preview_winged_helmet_fits.py -- NEW`
  to decode the actual archives in Blender 5.2.0. Copy the resulting
  `white-wings.fbx` and bitmap files from `source-textures` into a URP
  project's `Assets/WhiteWings`, put `tools/WhiteWingsInspection.cs` in
  its Editor folder and run `WhiteWingsInspection.Build` in Unity 6000.5.7f1.
  The preview disables SRP batching during capture to keep the separate
  face and plate textures on their own submeshes. Both renders showed the
  Half Elf face and white wings after this change.
- All 45 helmet, item, PFS, client asset and Classic robe tests passed,
  including the 32-bit archive path. The four launcher package, manifest,
  preflight and launcher suites passed. The isolated signed QA install
  passed update, check and a 20-second Play session. The DLL logged Classic
  defaults. No login or player wear review took place.
- A future promotion needs the then-current public release counter, a
  matching proxy catalog (0.14.6-dev for this baseline), release signing
  and re-verification of the complete client. Keep the private QA key and
  development catalog out of production. The client needs a full restart.
  No server reload is needed. Retain both predecessor archives for rollback
  together under a newer signed release if published.

## Player guide

The private Equipment and Recent changes draft for the existing Vigil
guide now describes the gold arches and white wings. Rebuilding 654 pages
changed only those two pages and the search index. Item numbers, rewards,
catalog, commands, zones and home summaries need no additional edits for
this visual change. Five Node tests passed. Two of 24 Python tests still
flag existing development language in Combat and its search entry.
The refresh ledger has unrelated outstanding reviews. No guide or public
release label was published.
