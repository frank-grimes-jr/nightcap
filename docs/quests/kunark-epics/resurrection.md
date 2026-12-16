# Combined epic QA â€¢ December 13, 2026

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

## Response QA

Git test a11657b7e matched the original combined tree. A second, isolated native run found a 96% rez on 10,000 lost XP at 299,182,600 starting XP gave 9,592. Replaying the answer sent two completions despite crediting XP once. The initial private fixture also retained MaxExpLevel 50. Both level rules must be 60 on the private copy before testing a level 55 recipient.

The follow-up changes Client::OPRezzAnswer in client_process.cpp to multiply before division using integer arithmetic, rounding only fractional XP down and guarding overflow. Client::Handle_OP_RezzAnswer in client_packet.cpp requires a pending offer with the matching spell before dispatch, logging or completion. This is shared resurrection code. Include ordinary Classic resurrection and decline in regression QA. No spell percentage or custom quest change. Rebuild the zone and restart the paired runtime for installation. No extra SQL or client change for the follow-up.

Run python docs/quests/kunark-epics/check_answers.py artifacts/epics/accept against the retained evidence. The private native diagnostic a3b350e7b4ce5554a87e39ebd1fc5d5dd0cc867f21fb9cd64e48cfbdc7363464 used the affected handler bodies on the retained build base. Two synthetic Client objects used the zone world-message handler over local loopback in memory and the recipient packet queue. No network world, login service, or GUI. Eligibility used the isolated era rule. All 24 cases covered 5532 and 805532, all three Cleric slots, direct and reloaded corpses and both decisions. All 12 accepts credited exactly 9,600 XP, persisted the spent state and requested one move to Karnor 102 at (-772,-91,9.75). All 12 declines retained 10,000 recoverable XP with no move. Replaying every response added no XP, move or completion. No assertion of actual zone arrival.

The diagnostic reran 48 click controls including Magician pet ownership, 48 Shissar checks and all 16 final journals plus two paired deliveries, with 18 histories and zero active tasks. Script and reward delivery remain separate. The previous encounter results still have the limitations in [Kunark QA](kunark-qa.md). Wiki impact covers resurrection credit and epic access on release. No public release or ledger advance.

## Connected probe follow-up · December 16

[Two-client evidence](../../qa/kunark/summit.md) covers staged saved
corpses with both Sprinklers. Cross-zone acceptance restored 96% XP
and moved the recipient. Declining 805532 preserved the opportunity
for a later accepted cast. Natural deaths, expired offers, duplicate
replies and owner client acceptance remain open.

## Remaining player QA

Follow the [paired deployment and class checklist](README.md) on an isolated copy. Rebuild the matching zone with the updated header and restart the paired game runtime. No additional SQL, client or item-cache change for this fix. Test a fresh corpse and a saved corpse in Timorous Deep with each Sprinkler, accept the resurrection from the second client and check location, XP and repeat behavior. Verify expiry refusal. Check the full class routes, inventory pressure and actual client journal history. Native diagnostics did not test a connected player's acceptance or a complete quest walk. No combat tuning or repeat of the boss matrix. Wiki impact reviewed, no public change before release.
