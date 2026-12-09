# Dungeon reward graphics · December 9, 2026

Installed on LocalDev and production for owner visual QA. The reviewed gameplay change `f38a13bb0` passed through dev and test and was promoted separately to main, keeping unrelated progression work out of this release. The owner authorized an empty-server rollout.

## Verification

The 36 dungeon tests and five stat tests passed. The temporary SQL rehearsal rejected missing, mixed and altered preimages. Both targets reproduced their own predecessor zone binary before relinking. Their isolated rehearsals applied, replayed, reversed and reapplied the migration. Cache comparisons verified all bytes outside the permitted appearance fields. Each native validator passed 441 dungeon and 128 Lantern checks.

The [LocalDev receipt](local-verified.json) and [production receipt](production-verified.json) record independent open-server checks. Both targets passed 51 schema and 671 content checks, the Lantern checks, player-data preservation, item table fingerprints and 12 stable zone workers on the paired build. The stopped backups and private state checks stay with the corresponding release stages. Production had zero players before maintenance and after the gateway drain. An inventory read after reopening verified eight saved copies across seven changed definitions, including gloves 960229 with icon 2126 and material 3. No instance appearance overrides were present.

LocalDev rebooted after the December 8 SQL change and image selection, before the original readiness receipt. On December 9 the recovery check authenticated the same manifest and stopped backup, pinned the observed restart and service timestamps, and verified the locked configuration, workers, cache and all 117 expected state checks. The market advanced once from epoch 65 to 66 within four seconds of native world startup. The operator restored the original configuration, reopened access, checked again and ran a separate verification. No SQL replay or backup restore occurred. The independent receipt records this exception.

## Scope

All 426 standard rewards and both expedition miniboss sets were reviewed. The shared pool has no armor-class distinction. Use a matched plate set across the four level bands, with silver Normal, gold Polished and blue Ascended inventory artwork. Worn plate is material 3 at all three qualities. Drelzna’s Midnight Gloves and Reedwoven Watcher Boots use leather 1. Kedge Deepcurrent Robe uses the Robe of the Kedge appearance, icon 940 and material 14. These choices preserve all-class eligibility. Colors describe the icons only.

The RoF2 default A_DragItem sheets use vertical 40-pixel cells numbered from 500. The old arm, wrist, hand, leg and foot art mixed chain, a single boot, cloth gloves, pants and shoes. The armor sets use sheets containing icons 2109–2136. The wrist, hand and boot shapes were checked against Defiant plate. Shoulder, back and waist icons now show a pauldron, cloak and belt. They have no separate worn mesh. Held pairs use existing matching models for greatblades, pikes, the trident, knuckles and bows. Jewelry, face items, bags and correctly paired held designs retain their art.

The 228 affected IDs comprise 100 visible armor pieces, 60 accessory icons including both expedition mantles and 68 held items. Only icon, material and idfile can change. No inventory, slot, augment, dye, ornament, stat, click, quality, saved reward or drop policy edits. The same IDs cover existing copies, pending claims and future drops.

## Release and recovery

Use tools/dungeon_appearance.py through dungeon_catalog.items(), then regenerate the catalog and dungeon_refresh_contract.py checks. The October captures stay frozen. The two expedition contracts repeat item checks. Ship the matching dungeon_service object in zone and regenerate shared items via the supported whole-runtime restart. Retain the existing world, shared_memory, spell cache, quests and signed client. A quest or rule reload cannot install this change.

capture.py authenticates the previous Yael deployment. build.py relinks its 144 inputs to reproduce each baseline, changes the dungeon header for the single consuming unit and compiles a matching validator and layout. rehearse.py tests temporary rows, drift, missing and partial states. package.py seals the target receipts, SQL pair, release helpers, validator, zone and both contracts. release.py prepares a disposable item database, checks repeat application and rollback, and compares the resulting cache in both directions. It requires fresh branch ancestry and local validation for production.

Require unchanged generation, no players, locked admission, saved-state and market checks, a verified full stopped backup, guarded SQL and paired image selection. Verify 12 workers, all content, cache and admission independently. On uncertainty hold access closed and inspect receipts, selected image, database and cache before taking action. Never replay an activation. For a confirmed afterimage use the sealed inverse only while stopped and after a fresh backup and guard check. Restore the exact predecessor image and regenerate items, verify the original cache and full preimage contracts, then reopen. Preserve current player data throughout recovery.

## In-game QA

1. Fully exit RoF2 and reconnect. Inspect existing Polished Elder Lanternwatch Gloves 960229, Oathkeeper Helm 960217, Stonepath Greaves 960232 and Keeper Runeseeker Bracers 960082. Expect gold gauntlets, helm, leg plates and a bracer. Check augments and item training progress.
2. With appearance overrides removed and Show Helm on, equip the pieces. Check hands, head, legs and the visible wrist in third person and from another character. Zone and relog. Plate should persist. Dyes and ornaments may intentionally override base graphics.
3. Hail the Keeper outside Befallen. Complete a Raid checklist, claim the personal reward and compare the same design at the same quality with an existing copy. Check Normal from Grind and Ascended where available. Check the final drops in Najena, Upper Guk and Kedge for leather gloves, leather boots and a robe respectively.
4. Verify shoulder, cloak and belt icons. Equip Wayfarer Knuckles and a Lanternwood Longbow in their usual slots and compare the models. Check that inspection, bonuses and clicks agree with the earlier copies.

The wiki review covers Raid & Grind, Features and Recent changes. No command, home summary, zone source, numerical catalog or balance change is required. The 624-page build, 20 wiki and refresh tests, search, equipment and build lab checks passed. The refresh check included the working tree and still reports unrelated changes since October 24. Leave that review backlog intact. The public wiki has not been republished.
