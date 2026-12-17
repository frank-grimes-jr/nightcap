# Instance Keepers on Kunark

December 17, 2026. Production release kunark-keepers-20261217-v1 from c8e821bfb.
Closed admissions and confirmed zero players before the stopped backup.
Verified the running zone hash below, unchanged world, shared_memory and
item and spell caches, unchanged player progression, inventory, spells,
AAs, tasks and faction digests, Kunark rules and 223 Hate spawn records.
All 15 processes passed verification and the gateway reopened. Owner
entry, re-entry and group acceptance remain pending.

Production reported expansion 1, dungeon state enabled at revision 2026101601,
and no active Hate allocation. East Commonlands keeper 998812 resolves to
hateplaneb (186). Legacy 76 remains reserved for existing runs. The Classic-only
Enabled() check returned false before a new run could reach allocation.
server-mods/code/zone/dungeon_service.cpp now accepts server eras 0 and 1.
Leave storage, content, level, personal admission, group and reset checks in place.

## Evidence

- Six test_hate_keeper*.py cases passed including the compiled gate matrix.
- All 722 schema and content checks from the retained build matched live SQL.
- test_dungeon_*.py had the same 11 failures on main and candidate with local
  Docker access. The local metadata test requires Docker. All 31 passed in a
  separate harness supplying 46b8d2ebf:era.json for historical Classic generation
  and common/personal_era_policy.h for the extracted journal test. Neither
  workaround changed the checkout, server configuration or deployed data.
- Unmodified relink reproduced the live zone SHA256
  b6e4e07455f9533ea1c17ba36d38cd8673d7df978a58cb44294fec426c5559a4.
  Replacing only the keeper translation unit produced
  1e456a188899262af3b1a8266d11dccdd11c2dd8407edbe940c7f42f5e146e68.
  Retain the paired production catalog. No client, quest or SQL update.
- Wiki refresh reported historical drift. This restores documented keeper
  behavior without changing the player instructions or catalog.

## Release and owner QA

Use a closed, empty game restart with the matching zone binary. Retain the
prior image and player data. Verify worker health and active era before reopening.
At level 46+ in public East Commonlands near -346, -1570 hail the Hate keeper.
Choose Raid or Grind to start, check Status and use Enter after leaving to verify
the same run. Verify Join as a group member and rejection below level 46.
Check an ordinary managed keeper offers both modes. Do not reset active runs.

## Legacy reservation recovery, December 17

The first Kunark fix enabled new runs but old reservations still routed hails
and popup resets to Perl. A normal temporary reservation now offers Raid,
Grind and Reset. Confirm outside at the public keeper within 30 seconds.
Only the caller's membership is released. Others keep access, the original
allocation remains, and recoverable corpses block departure. Choose a mode
after confirming. Existing managed owner and occupancy checks remain.
Use Raid for eligible progression kills. Master Yael still requires public
The Hole. The correction does not make legacy or Grind kills eligible.

QA with a legacy Solusek B reservation, then check Permafrost, Fear and
East Commonlands for Hate. Confirm stale links cannot reset a newer run.
Check personal Raid credit in the Quest window and verify re-entry. Source
tests exercise the extracted branch for every catalog entry, confirmation
expiry, mismatched generation, corpses and inside-instance rejection.
The one verified missed objective was rehearsed separately against a temporary
copy. Wrong boss and repeat attempts changed zero rows. No player identifiers
or operational SQL are published. Wiki review found historical drift. Existing
mode and eligibility guidance remains applicable. Document the legacy reset
prompt in the next player guide refresh. Zone restart only, no client update.

Live legacy-keepers-20261217-v2 from 9a98d3e7d. Verified the stopped backup
and one missed objective. The initial verifier reused the binary digest variable
for the quest comparison and reverted the image with admissions closed. Separate
variables verified both images without replaying the correction. Verified the
new zone, 15 processes, caches, 722 SQL contracts, persisted counters and open
gateway. Seven keeper and four lifecycle tests passed. Owner gameplay QA pending.
Dungeon guide source updated.

Public guide verified in 20261217-kunark-expeditions-v2. See docs/releases/kunark-wiki-2/.
