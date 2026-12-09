# Personal-era progression candidate

Implemented the first normal Quest-window expansion credential and separate
personal access checks for zones, level caps, ordinary spells and curated AAs.
The fixed objectives are Nagafen, Vox, Yael and either Innoruuk or Cazic-Thule,
then the Ancient Chronicler. No additional power reward or Phinigel requirement.

Source review, compiled behavioral excerpts and isolated SQL checks pass. The
guarded migration inserts six content rows and refuses eight kinds of existing
task references. Both environment schemas passed20 migration cases; a separate
ten-case real SQL fixture validates personal Raid kill proof. Native persistence
tests cover write failures, retry, callback ordering and surviving checkpoints.

The implementation preserves the current normal-spell compatibility baseline,
original class requirements, early scribing, custom effects and earned XP.
Production-policy tests cover2,112 AA ranks. The retained LocalDev AA object has
an older1,845-rank policy; its IDs are a subset and its implementation is retained
for this scoped build. This release does not claim to repair that prior parity
difference or expand the actual test-server AA pool.

Not included: future expansion boss lists, unreviewed Kunark spell/AA additions,
automatic server-era release, retroactive title-counter credit, additional item
or stat rewards, public wiki publication, or production progression deployment.
Only Classic is marked release-ready; future release manifests must be reviewed.

Native shipping-source reconstruction, build and independent preservation review
pass; see the native evidence README. Still open: paired LocalDev runtime
installation and independent verification, then visible Quest-window and encounter
acceptance. The test QA spike is in docs/quests/personal-era/README.md. Promotion
was authorized by the owner on December 9 for live QA; player acceptance remains open.
