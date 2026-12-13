# Epic click eligibility • December 13, 2026

Local follow-up to [the isolated QA findings](kunark-qa.md). The earlier report and its analyzer describe the failing baseline. No shared installation, client changes, wiki publication or owner acceptance.

The type 5 item check in Mob::CheckItemRaceClassDietyRestrictionsOnCast now consults KunarkEpics::ClickOwner when the primary class fails. The exception requires the exact original or dedicated Ascended ID, expected effect, exact owner mask, CanEarnEpic and CanEquipItem. Those checks include current ownership, effective era and race. Existing primary access stays intact. An exchange, possession or a previous class slot cannot grant eligibility. No changes to equip-only effects, other item tiers, spells, AA ranks, gear power or content.

## Isolated results

Each row covers both items and all three class positions on level 60 synthetic characters. All 48 passed the class check.

| Class | Original / Ascended | Effect | Result across six cases |
|---|---|---|---|
| Cleric | 5532 / 805532 | Reviviscence | Six correct requests to the world boundary with a known-good corpse |
| Druid | 20490 / 820490 | Wrath of Nature | Six applications |
| Monk | 10652 / 810652 | Celestial Tranquility | Six applications |
| Shaman | 10651 / 810651 | Curse of the Spirits | Six applications |
| Necromancer | 20544 / 820544 | Torment of Shadows | Six applications |
| Wizard | 14341 / 814341 | Barrier of Force | Six applications |
| Magician | 28034 / 828034 | Manifest Elements | Six pets assigned to the Magician class and correct owner |
| Enchanter | 10650 / 810650 | Speed of the Shissar | All six still rejected by the separate spell level check, message 197 |

The class regression reproduced the previous failure and passed after the change. Run Python with tools and tools/tests on PYTHONPATH and include test_kunark_epic_clicks in the [epic suite](README.md). All 62 tests passed. The actual spells.cpp compiled separately against the candidate overlay. The isolated diagnostic used the same baseline spells.cpp with the new cast gate and the private expansion rule standing in for the per-character era lookup. It reused the earlier control targets. The release and Classic negative tests exercise the extracted production method with a fixture for membership and era, not a connected client.

Private artifacts/epics/clicks contains the trace checker, inputs, results and build scripts. Diagnostic SHA-256 c0a33d3ccd3b4636cc84f6a25ec9bbe56dab6b66eb75eb657ab269fdfc4bec8c. Both shared ruleset 1 checks returned Classic and cap 50. The independent corpse initialization and Enchanter buff restrictions still block release.

## In-game acceptance

Use the paired epic release procedure in README.md with a rebuilt zone and a full game restart on an isolated copy. No additional migration or cache change for this fix. In Karnor's Castle, repeat each row with the owner in each slot. Use a Drolvarg sentry for hostile clicks, self for buffs, a newly created player corpse for the Cleric, and verify pet ownership and attack commands for the Magician. Check inventory clicks after class release, a personal Classic lock, and a nonmember. None should gain the new permission. Confirm level, cooldown, power-source and unrelated restricted-item behavior. Retest Enchanter and reloaded corpses after their separate corrections. Review the public epic and multiclass guides at release.
