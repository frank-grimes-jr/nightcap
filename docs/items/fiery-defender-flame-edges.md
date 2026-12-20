# Fiery Defender edge coverage

The owner reported sparse fire on one long edge after installing
[game 2026121901](fiery-defender-flames.md). The reference shows a continuous
band of fire from guard to tip. Signed game **2026121906** ships the paired
emitters from offline test 2026121902. See the [production receipt](fiery-defender-flame-edges-live.json).

## Placement

The previous archive had 24 points on one side of the IT160 hilt axis.
In the shared root coordinates the hilt runs along X with Y=0 and Z=1.
All 24 points have Z between 15 and 17. Their X positions run from 161 to
1032. These are signed native translation units of 1/256.

`tools/fiery_defender_flames.py` keeps those 24 transforms. For the opposite
edge it rotates each point and its orientation half a turn around the hilt.
The paired translation is (X, -Y, 2-Z). This preserves the spacing and the
different original P11 orientation. IT160 now has 48 attachments sharing
one TFIRE2 effect at scale 0.50 with 100 ms frames. The blade, flame bitmaps,
other weapons and combat code stay unchanged. Both grips and all qualities
using IT160 share the result. An ornament can replace the model.

The builder uses the three private slots for the IT160 skeleton, reference
and actor, then appends records. It rebuilds the chain at the end of the
WLD so dependencies precede their users. No unrelated fragment is renumbered.
Use the original pinned RoF2 input, as the builder applies both changes.

## Checks

The independent PFS reader in `tools/tests/test_fiery_defender_flames.py`
compares all other entries and the original records against the reconstructed
pre-change WLD. It checks exclusive references, original transforms, both edges,
backward references, the hilt, guard and tip. The six Python/native suites
listed in the [first release](fiery-defender-flames.md) ran 26 tests, all
passing. The package, manifest, installer and preflight Go suites passed.

The offline launcher verified 133 patch sites. An isolated install and
second check passed. All 151 installed file digests matched. Only
`gequip.s3d` differed from game 2026121901. Reading both installed
archives confirmed 24 matching X coordinates and opposite offsets of
14 to 16 native units. The plot shows positions only. The client may
blend the two rows differently as the camera turns.

| File | SHA-256 |
| --- | --- |
| Equipment through 2026121905 | `c6d20dddbd07d895a048b3e64d629b2a901f2aeb529f8e816ad349bc879b22d3` |
| Equipment in 2026121906 and offline QA | `60f1dbae088ac1839e4b2f503458e3bbed139dce7b146cae062394d7c7ffe82d` |
| Test manifest | `3ab062343228fe98d7ada5619ab10da539d0186e7633ce15507df3f99a228521` |
| Test launcher | `73b3a19d710bc43af9b14bb8e78b0698815a632f1208781989bc0f1b32a10b38` |

## Production delivery

Main `6ff8da858` shipped December 19 local time (December 20 UTC).
The launcher verified the production signature and all 151 public file
downloads. The upgrade from game 2026121905 replaced only `gequip.s3d`,
preserving the other 150 file records and URLs, all 61 earlier notes and
the retirement list. A second inspection of the isolated client found
all files current. Settings and the game executable were unchanged.
Desktop 2026121705 and the starter archive stayed in place. The game
and database stayed healthy without a service restart or data change.

For rollback, sign a higher game release against the then-current manifest
using only the previous equipment from 2026121905. Its bytes match
2026121901 and retain the size and timing fix. Preserve unrelated files
and notes. Restart the client to reload global equipment.

## Visual QA

Native rendering and owner acceptance remain open.

1. Fully exit EQ and select Play in the regular Nightcap launcher. Check
   character loading and equip Fiery Defender with no ornament. Repeat with
   Ascended Defender.
2. From each side, look for continuous fire on both long edges at the guard,
   middle and tip. Compare at a fixed zoom and rotate the camera. Check
   idle, movement and attacks. Watch for excessive brightness, doubled
   outlines, visible gaps and frame drops from the additional particles.
3. Out of combat with an empty offhand, switch from 2HS to 1HS and back.
   Check attack skills, existing stats, shield use in 1HS and the same
   flames in both grips. Zone and relog. Check Avenger as a control.

## Wiki review

The private guide in `artifacts/defender-edges-20261219/production/guide/wiki`
started from the 661 matching public files for `20261219-reliquary-v1`.
Only the Paladin article, Recent changes and search index changed.
No catalog, command, feature or home page changes apply. All 654 pages
built and five Node suites passed. Two existing Combat wording checks
and the October source review backlog remain open. The public wiki
stayed on the Reliquary release.
