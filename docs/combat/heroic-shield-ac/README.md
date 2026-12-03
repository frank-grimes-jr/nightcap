# Heroic STR and shield AC candidate — December 3, 2026

This implements the historical THJ workbook reference of one hard AC per ten heroic STR at the default multiplier. It is not a claim that THJ's complete mitigation formula is known. The existing heroic multiplier and StrShieldAC data-bucket bonus are retained. For players with NightcapTHJBehaviors enabled, the cached contribution now applies once after caps, including without a shield and in the display/tuning paths. Previously it only extended the soft cap while shielded.

Shield protection already existed and is preserved. The protected component now uses eligible base and augment item AC, with the same host recommended level and separate rounding as ordinary item bonuses. Rejected equipment and misplaced chest-only raid augments cannot supply protected shield AC. Worn-effect AC stays ordinary AC. No custom item definitions, spells, AA ranks, class softcaps, shield return formula or client assets change.

## Verification and activation boundary

Native baseline: current main ad375c13, shipping zone SHA-256 `656b744914f1c19837476667685de3678d0952e98ee16ba131a744039c1f8189`. The build script reproduces this exact binary before patching the effective retained source. Only attack, bonuses and tune objects change; mob.h adds nonvirtual method declarations and no fields. Existing world, launcher, quests, item cache and client pairing remain unchanged. Activation requires a supported zone-binary rollout; no SQL or rule catalog migration is needed. Production's supervisor restarts the entire runtime when a child exits, so do not kill a zone to refresh it.

`build_native.py` uses the retained isolated builder `nightcap-qa-build-20261127`; `approved.patch` is the exact four-file implementation patch, including the previously untracked tuning source. `native-build.json` records source and link fingerprints when the build completes. The unit fixture extracts actual source functions and compares the original shipping AC functions. Its item/character dependencies are explicit stubs, not an authenticated gameplay session.

Validation passed: 7,544 actual-source fixture assertions and 1,264 reproduced shipping mismatches. The production-baseline linked candidate is `6652f9ed72fcff8998281cf69b447c00234ab6c54da4730d829ea6f6b57b9fd9`; all 141 retained link inputs match. Native dependencies and missing-config smoke checks pass.

LocalDev uses the earlier bag-sort baseline `123252ca3d4bfe445f96adfe6646d60b4c6b64a8f4f7131b088999e7cefebc3a`. `--local-baseline` builds the same patch against that exact source, preserving its unrelated Raid behavior. Do not install the production-baseline binary on LocalDev as an incidental Raid update.

In-game acceptance, main promotion and production activation remain pending. See [QA](QA.md). Current dev/test diverge from main; the candidate is built from current shipping source, not an old dev runtime. No active game runtime or database has been changed by this task.

## Review and limits

Independent review found no blocking issue in the shared eligibility predicate, post-cap heroic accounting or side-effect-free shield reader. Existing GetRawACNoShield diagnostics still use raw shield AC; the actual MIT and GetDisplayAC paths use the corrected calculation. TuneACSum retains its preexisting bot-cap differences; player parity is tested. Food heroic ordering and bot/NPC behavior are intentionally preserved.

The Claude audit was rejected by automatic approval review because repository contents could be sent to an external service. Codex review and local native validation were used instead.
