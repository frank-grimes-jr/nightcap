# Combined epic QA • December 13, 2026

All three previously reported issues passed their isolated regression checks in the local candidate. This supersedes the blocker status in [the first Kunark run](kunark-qa.md), [class eligibility](clicks.md) and [Speed of the Shissar](shissar.md). The original results remain evidence for their own revisions.

## Correction to the Cleric finding

The earlier fixture constructed the corpse directly. It bypassed ZoneDatabase::LoadCharacterCorpse and Corpse::LoadCharacterCorpse. The latter already sets m_become_npc to false and restores cc.is_rezzed. The earlier result therefore did not establish that zoning or reloading normally saved corpses prevented resurrection.

In server-mods/code/zone/corpse.h both m_become_npc and m_rez now default to false before any constructor or database restoration. The loader still restores the saved state. Corpse::CastRezz still checks the current database row. No new grants, restoration of spent experience or changes to consent, loot, GM behavior or resurrection timers.

## Native comparison

Six trials per row per build, covering Water Sprinkler of Nem Ankh 5532 and 805532 with Cleric in each of three held slots. Counts are requests captured at the zone-to-world boundary for spell 1524. The test row stored 10,000 XP. This measures the requested amount before world processing.

| Synthetic target | Before | After |
|---|---|---|
| Direct construction over zero-filled memory | 6 requests | 6 requests |
| Direct construction over memory filled with byte 1 | 0 requests | 6 requests |
| Valid corpse via database loader | 6 requests | 6 requests |
| Already resurrected via database loader | 6 requests for zero XP | 6 requests for zero XP |
| Expired via database loader | 0 requests | 0 requests |

The two direct-construction cases are controlled tests of initial state. Only the loader cases exercise saved records. Private MariaDB, no player accounts, expansion 1, cap 60. The diagnostic used the retained native build and private expansion rule instead of the personal-era lookup. Its pre-fix corpse.cpp and corpse.h matched the candidate before this change. The updated build recompiled the corpse object with the new header. Native SHA-256 before 3a5b686bebec1adbdff6e939444544989496fdb4e1f8b320a8ea0b37c66459ef and after 0eb0f6b619e624a0da5f47939b1abdbdbbc4ed23b950f8a7308cd7fc0a811170.

## Combined checks and boundaries

- All 63 automated tests passed including tools/tests/test_kunark_epic_resurrection.py. The new test checks both initial states, refresh of saved status, expired and missing records, and no repeat XP.
- All 48 item/class controls and 48 Enchanter recipient cases passed. Both staff versions worked with each held slot. Level 49 was rejected. Levels 50 and above tested successfully.
- All 16 final reward journals persisted and refused a repeat acceptance. Two extra simultaneous deliveries stored all four paired rewards. Final counts were 18 completed histories and zero active tasks. Script callbacks, recipe output and delivery ran as separate stages.
- Run check_resurrection.py with the private artifacts/epics/rezqa/evidence directory as its argument. The companion check.py and boundary.py in artifacts/epics/rezqa verify the other control traces. The shared ruleset reads remained Classic, cap 50 with zero epic journals on both targets.

## Remaining player QA

Follow the [paired deployment and class checklist](README.md) on an isolated copy. Rebuild the matching zone with the updated header and restart the paired game runtime. No additional SQL, client or item-cache change for this fix. Test a fresh corpse and a saved corpse in Timorous Deep with each Sprinkler, accept the resurrection from the second client and check location, XP and repeat behavior. Verify expiry refusal. Check the full class routes, inventory pressure and actual client journal history. Native diagnostics did not test a connected player's acceptance or a complete quest walk. No combat tuning or repeat of the boss matrix. Wiki impact reviewed, no public change before release.
