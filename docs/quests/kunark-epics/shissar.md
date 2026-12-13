# Speed of the Shissar • December 13, 2026

Local follow-up to [the epic click checks](clicks.md). This resolves the Enchanter level rejection in the candidate. See the [subsequent corpse investigation and combined checks](resurrection.md).

## Scope

The original Staff of the Serpent (10650) and its dedicated Ascended reward (810650) both click spell 1939 at level 50. The spell has 255 in every class field. The normal buff rule interpreted this sentinel as a high-level spell and rejected even a level-60 recipient. The selected minimum recipient level of 50 matches the click requirement. This is a Nightcap policy choice.

In zone/spells.cpp, IsShissarEpicTarget checks the exact type 5 click, class mask, item identity, era and held Enchanter class, equip eligibility and player levels. CastSpell passes that result into a private overload of DoCastingChecksOnTarget. SpellOnTarget checks the current item and cast identity again at delivery. Other spells, procs, reflects, AAs and ordinary item variants keep the normal restrictions. Only the minimum-level rejection changes. No changes to spell data, magnitude, duration, stacking, targeting or global rules.

## Isolated validation

Each row covers both items with Enchanter in primary, secondary and tertiary positions. Haste is the native total with a starting value of 100.

| Target | Level | Cases | Result |
|---|---|---:|---|
| Caster | 50, 59, 60 | 18 | All landed, haste 166 |
| Other player | 50, 55, 59, 60 | 24 | All landed, haste 166 |
| Other player | 49 | 6 | All refused with message 197, haste 100 |

An independent 48-case run checked the eight epic clicks across the same class positions and tiers. All produced their expected control outcomes. Resurrection used a known-good corpse. The Linux diagnostic used synthetic clients and the private expansion rule in place of character progression. The actual candidate spells.cpp also compiled separately with the paired mob.h. Both shared environments reported expansion 0 and maximum level 50.

The 62-test epic suite passed, including tools/tests/test_kunark_epic_clicks.py. The heal-target fixture now isolates target selection from unrelated raid and heroic cast setup and retains the invalid-spell check. All 149 checks passed with test_heal_targeting.py using the local common/spdat.cpp and the Linux builder. Private evidence is in artifacts/epics/haste. Run boundary.py and check.py there from the checkout root against the retained inputs and output. Diagnostic hashes are 56999011cb79d36df98a966784609e58d5db15446d0a40e54356cbfbd69b5a33 for recipient tests and f536af3f9fefc2baedbd53ca8087c6d266d8d744fa7664d1da56e0f3c2a44baa for the eight-click suite.

## Release and player QA

Use the [paired epic procedure](README.md) with a rebuilt zone and full restart. No additional migration, client files or item cache changes for this correction. No shared deployment, manual acceptance or public wiki release. Review the haste and multiclass guides at publication.

In an isolated released-era copy, test the original and Ascended staves in East Commonlands on a personally unlocked level-50 Enchanter and with Enchanter in each additional slot. Remove existing haste, click on self and on another level-50 player, and check the buff and attack speed after the cast. Verify level 49 is refused. Repeat at 60. Test interrupted casts, class release, the personal Classic lock and normal buff stacking before promotion.
