---
name: nightcap-eq-texture-reference
description: Find and verify EverQuest texture references for Nightcap art. Use for EQ texture lookups, material studies, reference sheets, and authoring Nightcap textures informed by a zone, character, or equipment surface.
---

Start with the surface the artist wants to understand. A lookup should deliver an identifiable texture and what it shows. For a repaint, also record which visual decisions came from the reference and inspect the result at its intended scale.

## Find the source

In a separately authorized asset checkout, search `tools/extract/out/manifest.csv` first. Its rows mix EQ and WoW. Filter by game and archive or entry. Resolve `dest_path` relative to the CSV's directory. For example, to find Greater Faydark stone in PowerShell:

```powershell
$index = 'tools/extract/out/manifest.csv'
Import-Csv $index | Where-Object {
    $_.game -eq 'EQ' -and $_.source_archive -eq 'gfaydark.s3d' -and $_.source_entry -like '*stone*'
} | Select-Object source_archive, source_entry, dest_path -Unique
```

The environment extractor covers six zones and appends rows on reruns. A miss means the index lacks that entry. Check other archives appropriate to the subject, including object or character archives. When identification matters, verify the actual material/skin assignment or a client view before attributing a loose texture to a particular model. A contact-sheet caption is a search lead.

For a missing entry in a local RoF2 PFS archive, use the reviewed reader at `tools/extract/pfs.py`. Its Python API `pfs.read(archive_path)` returns a mapping of entry names to bytes. Read one relevant archive from the user's client, select the matching member and write any preview into the study workspace. Keep the client read-only. If paths differ, locate the current extraction manifest or local client before using these workstation paths.

For a Lantern zone study, run the paired LanternExtractor and LanternUnityTools 0.1.7. The example installation is under `asset-tools`. Stage a copy of the selected archive and any associated EFF files, point a working copy of the extractor settings at that folder and use intermediate format 0. The extractor can open EFF files with write access even in a terrain study. In the November 25 Scarp study, the local RoF2 Greater Faydark archive produced a zone mesh, material list and 32 PNGs. Verify the material index on actual triangles, then use the imported texture bindings and a player-height capture. The paired Trilogy/Unity 2021.3.18f1 / URP 12.1.10 setup still needs editor activation. A Unity 6 study copy ran the original terrain importer with one unrelated audio-editor API update and Built-in inspection materials. See verified workflow and limits (separate asset checkout).

## Inspect and use the texture

- Identify the image from its header. For example, the RoF2 `gfaydark.s3d` entry `citystone.bmp` begins with `DDS ` and decodes as 256 by 256 RGBA. Preserve the original bytes and alpha. Use a decoded copy for previews, and check transparency on contrasting backgrounds when relevant.
- For a reference sheet, label each swatch with its archive and entry. Keep enough of the native tile to show the repeat. Record client edition, source archive, entry, dimensions, detected format and SHA-256 of the source bytes with the study. If only a screenshot or sheet is available, cite that artifact and mark the archive attribution as provisional.
- For new art, describe observable features such as mortar width relative to block size, grass clump spacing, wood grain direction or the value difference between iron and leather. Carry the selected features into a new layout. Record the reference, authoring method and resulting file in the study's existing provenance format. Keep extracted reference files in the local reference area and ship only the assets selected for the requested delivery.
- Inspect a tiling surface in a 3-by-3 repeat and at gameplay distance for seams, scale and conspicuous motifs. Inspect an equipment or character texture on its intended UVs for orientation, seams and material readability. Report which surface or render you inspected and which checks still require the target client.

For a worked Nightcap material study, see `texture-lab/BASELINE.md` and the README in `texture-lab/unity/Assets/NightcapTextureStudy` under the same workspace. The study documents physical scale, reference-guided painting and Unity captures. Its Built-in renderer and 512px import cap were choices for that study.
