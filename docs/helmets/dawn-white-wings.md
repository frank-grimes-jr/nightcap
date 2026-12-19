# Winged Helm of the Dawn, December 19, 2026

**Live on OVH in game release 2026121904.** At 17:53 UTC, December 19,
2026, the launcher advanced from [the closed mask](dawn-mask.md) in
2026121903 to white wings and a visible Classic face. The owner approved
test 675836480. Main 0e24e7a6a kept the public proxy catalog and existing
market changes. [Signed production verification](dawn-white-wings-live.json)
records the public files, installer checks and server state.

The upgrade on a separate copy of 2026121903 preserved the executable
and settings and passed two launch checks. A fresh HTTPS verification
checked the production signature and all 151 files. The 149 other assets
kept their hashes and URLs. All 45 Python tests and five Go suites,
including installer, passed on the release checkout. All services stayed
up throughout helmet staging and publication. No database writes, game
reload, equipment changes, quest edits or desktop release.

Palwar still had Ascended Paladin helm 990500 equipped in the Half Elf
head slot before and after this release. Camil Silvermist 999521 still
used head material 90 in East Commonlands. In-game visuals remain open.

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

1. Fully exit EQ and select **Play** from the ordinary Nightcap launcher.
   Confirm game 2026121904 and visible helmets. Keep Classic models enabled.
   Inspect Palwar's equipped helmet. No new claim or item swap is required.
2. Inspect Camil Silvermist in East Commonlands near X -275, Y -1693.
   Check the High Elf brow, temples, feather color and collar from front,
   profile and rear at normal playing distance and close up.
3. Wear 990500 on a Half Elf with Paladin. Check the character window
   and third person. Confirm two white feather fans, brows clear of the
   eyes, visible skin down to the chin and no clipping or flicker while
   turning, sitting, running, casting and fighting. Use the live server for Palwar. The separate
   private test client points to LocalDev and has no copy of Palwar.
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
- Production kept the 0.14.6-dev proxy catalog paired with its current
  DLL. The private QA client and its key stay separate. For recovery,
  take the two 2026121903 archives from the retained predecessor, verify
  their hashes and issue a higher signed game release preserving any
  intervening changes. Never point the launcher at a lower counter.
  Fully restart the client after updating. No server reload is needed.

## Player guide

The public wiki stayed on 20261219-vigil-helm-v1. Its Equipment and
Recent changes still describe the closed mask. The private replacement
draft reproduced its 661 files before the change and replaced the old
text using `tools/winged_helmet_guide.py`. The 654-page rebuild changed
only those two pages and search. No further catalog, reward, command,
zone, feature or home changes are needed for the visual update.
Five Node checks passed. Two of 24 Python tests flagged existing
development language in Combat and its search entry. The October refresh
backlog and separate guide publication remain open.
