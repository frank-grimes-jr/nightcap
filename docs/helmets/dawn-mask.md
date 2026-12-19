# Winged Helm of the Dawn • December 19, 2026

## Live on Classic models

On December 19 at 16:58 UTC the signed game channel advanced from
2026121901 to **2026121903**. The owner approved test 39eac7547 for live
testing. Main fb0ba950d preserves the current Ascended item and proxy.
[Production verification](dawn-mask-live.json) covers the full inventory.

The installer upgraded a separate copy from the previous public release,
preserved its executable and settings and passed two launch checks.
All 151 published files verified against the production signature. Only
the two Classic character archives changed. The other 149 entries kept
their hashes and URLs. The desktop, starter, public wiki and guide stayed
unchanged. The 44 Python tests and five Go suites including the installer
passed on the release checkout. Game and database stayed healthy without
restarting services.

Read-only OVH checks before and after publication confirmed item 990500
equipped in the Half Elf head slot, and Camil Silvermist in East Commonlands
with material 90. No inventory, quest, claim, item or NPC writes. Visual
review of the new mask on Palwar and Camil remains open.

![Half Elf front](../../assets/winged-helmet/half-elf-dawn-front.png)

[Half Elf profile](../../assets/winged-helmet/half-elf-dawn-profile.png) ·
[All 24 Classic fits decoded from the game archives](../../assets/winged-helmet/classic-24-dawn-mask.png)

The close-ups use male Half Elf proportions in Blender. Both Half Elf
models have the same design. The upper feather now ends at 0.635 in model
space. The previous tip was 1.075. Measured from the unchanged 0.238 brow,
the wing rises 52.6% less. Six overlapping feathers sweep back from each
temple. A gold sun, swept brows, ivory eye insets, a continuous nasal ridge
and a fluted chin plate cover the face. The stock face provided measurements
for the snug fit. Omitting its triangles from HE90 keeps ears, lips and
beards inside the silhouette. The normal head remains available on unequip.

## Live wear test

Quit EverQuest completely and select Play in the normal
Nightcap launcher. On Palwar, enable helmet display and inspect the equipped
Ascended helm in third person. No re-claim, item swap or model change is
needed. Inspect Camil Silvermist in East Commonlands as a second check.
Use steps 2 to 4 below for movement and equipment checks.

## Isolated test and extended checks

1. Fully quit the game. Open the private launcher in
   `E:/EQ_Local_Dev/artifacts/winged-dawn-mask-20261219/local-qa`.
   Use its sibling `client` directory, configured for LocalDev. Confirm
   release 2026121903, Classic models and visible helmets. Leave the
   normal installation alone. The separate local server needs an existing
   character with the item for an equip check. No character data was copied.
2. With a Half Elf who has Paladin, such as Palwar where available, wear item
   990500. Check the inventory view and third person at ordinary camera
   distance. Look from the front, both sides, behind and below. Confirm
   opaque silver cheeks and chin, dark slots, a gold sun and two short
   feather fans. Look for skin, missing plates, flicker and neck gaps
   while turning, sitting, running, fighting and casting.
3. Toggle helm visibility, remove the item and put on an ordinary helm.
   Check the normal face returns, re-equip and zone. Verify the robe and
   alternate head 91 still draw as before.
4. Inspect Camil Silvermist in East Commonlands. Check the High Elf fit at
   the temples and collar. Compare both Half Elf genders, a small race
   and a wide race, then finish the remaining Classic race and gender
   checks. Record client release, race, gender, pose and screenshots for
   any defect. Later races are outside the supported set.

## How the candidate is built

* `tools/build_winged_helmet_blender.py` creates the editable source.
  `tools/export_winged_helmet_blender.py` exports the mesh with
  `replace_head` set. `assets/winged-helmet/candidate.json` records
  the source files, fit measurements, and separate hashes for the base
  generation and managed archives.
* Run `python tools/fit_winged_helmet_release.py --reference STOCK --installed MANAGED --output NEW`.
  Use the read-only RoF2 reference and verified release 2026121901. The
  output directory must be new. The base generator alone omits later
  content. The scoped pass checks the predecessor, bitmap, registration,
  palette slots and bones before substituting the 26 HE90 fragments.
  Both Barbarian fits occur in both archives. Keep all other records,
  including robes and HE91. The 3,440 triangles per fit use the existing
  human plate bitmap and a single native head bone.
* Run `blender -b --factory-startup -P tools/preview_winged_helmet_fits.py -- NEW`.
  Put the resulting `dawn-fits.fbx` and the source `humch0301.bmp`
  under `Assets/DawnMask` in the Unity URP inspection project. Put
  `tools/DawnMaskInspection.cs` under its Editor folder. Run
  `DawnMaskInspection.Build` to check the 24 meshes and render HAM.
* The QA bundle uses a temporary test key. The predecessor's 149 other
  managed files and removal list must match. The public game, independent
  Fiery Defender experiment and other test bundles are separate. Check
  the current release and counter again before any later promotion.

## Scope and rollback

This is a client appearance change. Item stats, Paladin eligibility, Camil's
material 90, quest, character inventories, proxy and server data stay as
they were. No zone or server reload is required. To leave the test, quit
the client and use the normal launcher. For a future public rollback, ship
the previous two archives at a new counter after checking intervening
changes. A full client restart reloads the archives.

## Pre-release verification

* The read-only LocalDev check found Camil Silvermist (999521) at
  X −275, Y −1693, Z 3.75 in East Commonlands with head material 90.
  This snapshot had the original stats. The separate live
  [Ascended Vigil upgrade](../quests/camil-chapterhouse/ascended.md)
  retains the same ID and material. Both versions use the new appearance
  on this client. This test does not deploy or reverse that change.
  Palwar was absent from this database. Use Camil for the local preview.
  A server containing Palwar is still needed for that character's wear test.
* Blender rendered the fitted mesh sheet. Unity 6000.5.7f1 checked 24
  meshes and produced the [Half Elf render](../../assets/winged-helmet/half-elf-dawn-unity.png).
  These are studio views. Every new fit still needs in-world review.
* All 44 Python tests passed across the winged helmet, item, Classic PFS,
  client gameplay assets and Classic robes suites, including x86 DirectX.
  Run with `NIGHTCAP_X86_PYTHON` set to a 32-bit interpreter for DirectX.
  The package, manifest, preflight and launcher Go suites passed on the
  dev checkout and on the isolated build with public configuration.
* Pair the QA launcher with main 42fe8923e and the 0.14.6-dev proxy catalog.
  The 0.14.7-dev catalog on the test branch is incompatible with this bundle.
  The controller rejected that mismatch. In a separate build directory
  the matched launcher installed 2026121903, passed Check, ran the isolated
  client for 20 seconds and closed it cleanly without login. The runtime
  log confirmed Classic imports and Classic defaults. All 151 hashes
  matched again after exit. See the
  [file and fragment comparison](dawn-mask-verification.json).
* The private wiki build first matched all 661 published files in
  20261219-kunark-dragon-loot-v1. Stage the separate Ascended guide first
  when preparing both changes. `tools/winged_helmet_guide.py` changes
  only Equipment, Recent changes and the generated search index. The
  654-page build and five Node suites passed. Two of 24 Python checks still
  flag existing Combat language. The refresh scan also reports the October
  review backlog. No changes to Features, commands, home, item and zone
  values, acquisition or public guide labels are needed for this test.
  The staged guide is under `paired-guide/wiki` in the artifact folder.
  The later [paired wiki publication](../quests/camil-chapterhouse/ascended-wiki.json)
  includes the Ascended item and the mask description.
