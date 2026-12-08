# Dungeon reward graphics · December 8, 2026

Candidate for LocalDev and empty-server production installation. The owner authorized main promotion and maintenance after tests, conditional on zero players. RoF2 acceptance remains open.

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

The wiki review covers Raid & Grind, Features and Recent changes. No command, home summary, zone source, numerical catalog or balance change is required. Public publication is separate.
