# Nightcap Recall

December 17, 2026. Live for owner testing. Fully exit EQ and the desktop,
reopen the normal Nightcap starter and choose Play. The signed desktop
and game channels both serve 2026121705. The desktop version still reads
0.8.0. Its release counter and executable digest identify the update.
See [release evidence](live.json). Visible in-game acceptance remains open.

## Findings

The General list used Ancient Attunement. The hotkey used Nightcap Recall.
The installed RoF2 string file already had both, but a character file still
held the literal caption `Unknown DB String 22200-2` for button E2340.
Changing the signed string file alone leaves that saved text behind.
The owner's local button on bar 1, page 1, slot 11 was backed up while the
game was closed. Only its caption changed. No managed asset was edited.

Read-only OVH inspection found rank 22200 on 36 of 38 previously played
characters across five accounts. Both missing characters last played before
November 27. One additional character had never logged in.
LocalDev had four previously played characters without
the rank. These counts do not reproduce a recent grant failure in game.

## Implementation

- Keep AA family 2220, first rank 22200, spell 42604, zero cost and charges,
  General type 1, mask 131071, Classic access, five-second cast and independent
  600-second reuse. The database and spell name stay Ancient Attunement.
- In `server-mods/code/zone/aa.cpp`, successful ownership load and legacy
  retirement precede `EnsureNightcapRecall`. Check catalog identity and normal
  eligibility. Save missing ownership through `PersistEarnedAAState` before
  sending the first profile. Existing ownership needs no write. Never infer a
  grant from `pok_attuned`, player age or another character on the account.
  An uncertain transaction invalidates the session. Reconnect to reload it.
- `RefundAA` retains this rank. `SendLoadedAlternateAdvancementTable` sends
  ownership after the rows on every full rebuild, including UI refresh,
  class adoption and level changes. `global_player.lua` explains Hotkey
  on first login after confirming ownership. Players choose their own slots.
- `tools/client_ecommons_hub.py::recall_strings` upgrades only the known old
  type 1 title. Types 1 and 2 now both read Nightcap Recall. Keep type 4
  and the unrelated type 6 poison. `preflight.CheckRecallStrings` guards the
  game packager against missing, stale or duplicate records.
- Before managed RoF2 Play, `eq-launcher/internal/installer/recall.go`
  checks ordinary top-level character files for the Nightcap server.
  Only E2340 buttons in HotButtons sections with blank, Unknown, old default
  or matching lookup-error captions change. Preserve custom names, icons,
  slots and other bytes. Save and verify a content-addressed original under
  `.nightcap/recall/` before atomic replacement. A conflict or read failure
  leaves that file alone, logs a warning and retries next Play.

## Release and recovery

1. Check the current signed predecessor, catalog and active zone source.
   Ship a complete matching zone build and the global quest together. Follow
   the normal coordinated game rollout. Do not kill individual OVH workers.
   No new SQL, rule, world change or cache rebuild is required for Recall.
   Existing characters recover on their next zone load. Do not bulk-edit
   player rows or reset timers. Other integrated features keep their own gates.
2. Regenerate dbstr_us.txt from the latest verified managed file. Validate it
   with the packager check even for a delta release. Publish the game asset
   and the rebuilt desktop launcher through their separate signed channels.
   A notes-only update cannot repair the saved caption. Pair the class-17
   capable Hailstone build from `docs/qa/cairnwright-hailstone/nightcap-preview.patch`
   for that optional client. Desktop 2026121705 includes this preview.
3. Roll back with a compatible zone and its paired prior Lua grant, keeping
   all earned ranks. Use higher signed counters for client corrections.
   With the game closed, recover only an affected caption from its matching
   backup. Do not overwrite later changes to a player's hotbars.

## Automated evidence

- The production control relink reproduced the live Sale Satchel zone
  byte for byte. Recompile aa.cpp and exp.cpp with the matching headers.
  The sole client.h addition is a nonvirtual method declaration. The
  production image adds one layer replacing zone. World, shared_memory,
  loginserver and ucs kept their hashes. The matching global_player.lua
  was installed while the game was down.
- `tools/tests/verify_aa_tbs_native.py` passed 12,672 eligibility checks.
  All 17 primary classes passed simulated missing grant, reconnect and refund.
  The fixture also checks failed commits, wrong price and denied progression.
  The transaction boundary is simulated. The level-50 exception is Dimensional
  Armory. Run against a full source overlay with aa_ability.cpp.
- Lua 5.1 passed `test_recall_login.lua`, `test_thj_aa_grants.lua` and
  `test-pok-class-status.lua`. With tools and tools/tests on PYTHONPATH,
  `test_client_ecommons_hub`, `test_multiclass_ui_refresh` and
  `test_item_attunement_list_native` passed 12 checks, including native list
  predicates for the 16 primary classes supported by RoF2.
  All 23 additional cooldown tests passed on the integrated baseline,
  including relog, class changes and 72,630 ordered pairs of AA families.
- `go test -count=1 ./...` passed from eq-launcher. The optional
  `NIGHTCAP_RECALL_INI` and `NIGHTCAP_RECALL_STRINGS` checks used a disposable
  copy of the reported profile and a generated catalog. The exact title was
  the sole change to installed source 87991fb6. The staged SHA-256 is
  `186e8989a0e4b0cca3f7244c7aeef2aefa5f7606a53c6724c6691d1ffdc26573`.

## Wiki review

Run `wiki.py` here with the Sale Satchel source root containing wiki/,
a new private destination and the 20261217-sale-satchel-v1.tar.json
manifest. All 661 predecessor hashes matched. The build produced 654
pages. The seven affected articles are Travel, Getting
Started, Commands, Combat, Features, Home and Recent changes. No item,
zone catalog, numeric data or command syntax changes. Historical notices
stay dated. Published 20261217-recall-v1 after both signed updates.
Verified all 661 HTTPS objects and the root page, 35 layout checks,
Recall search and the Features link. Only seven pages and search changed.

Five Node suites passed. Python passed 24 of 27 checks with the same three
inherited language failures in Combat, search and Kunark Equipment.
`check_refresh.py --ref HEAD --include-worktree` still reports the October 24
review backlog. Keep the ledger unchanged. The separately staged Safe Fall
guide will need to use the new predecessor.

## In-game acceptance

1. Restart the launcher with EQ closed and press Play. Make two level 1
   characters on one ordinary account and another on a second account.
   At first entry in East Commonlands, press V, select General, clear
   Can Purchase and Recommended AA. Each character must already own exactly
   one Nightcap Recall, without a purchase, a relog or a new hotbar slot.
2. Pick Hotkey, place it in a free slot and reopen the AA and inventory
   windows. Add a class at the Ancient Chronicler. Zone to West Commonlands,
   camp, switch accounts and return. Verify the same name and slot throughout.
   Check an existing old button, a custom caption and a character with a
   stale flag but no saved rank. Check a Dwarf Cairnwright on paired Hailstone.
3. Activate from West Commonlands. Expect a five-second cast to the East
   Commonlands tunnel with unchanged bind. Reconnect during the ten-minute
   cooldown. Verify the label, remaining wait and independent Origin timer.
4. On a disposable test character, refund AAs and log back in. Recall must
   stay owned. Check other paid refunds, points, unrelated buttons and
   unchanged character settings. Record visible results separately.
