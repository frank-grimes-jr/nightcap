# Kunark equipment and keyless travel • December 13, 2026

Private QA only. This supersedes the key instructions in original-peak.md. LocalDev and production both read expansion 0 and level caps 50 after the change. Only private QA reads expansion 1 with caps 60. Personal era credit and the level 55 Peak minimum remain in place.

## Equipment

[Reviewed floors](progression.csv) cover 77 pieces across eleven seven-piece sets, six lower-level Crescent pieces, five silk options and 33 additional named or raid drops. Crescent Wrist Wraps 1613 had no qualifying direct route. Shared Classic drops, VP items, custom gear and quest components such as Gnarled Staff are excluded. Normal, Polished, Exalted and Ascended use 40%, 60%, 80% and 100% of the listed floors rounded to five. Stronger existing values win. No weapon ratio, ordinary stat, focus, click, spell, socket or AA changes.

Seven distinct Ascended pieces, one wrist, before buffs, caps and augments. These are item sums. Actual healing and damage still need playtesting.

| Set | HP | Mana | Healing Amount | ATK |
|---|---:|---:|---:|---:|
| Donal’s | 60 → 410 | 220 → 565 | 45 → 105 | 0 |
| Jaundiced Bone | 40 → 410 | 310 → 610 | 40 → 105 | 0 |
| Deepwater | 100 → 490 | 100 → 370 | 20 → 60 | 0 → 45 |
| Cobalt | 100 → 535 | 0 | 0 | 0 → 50 |

## Reproduction and recovery

After the private gear and original Peak migrations, use progression.py to emit SQL. Verify the internal network, synthetic characters, empty sessions and private DB hostname independently. Snapshot the four fields on all 484 IDs, zone flags and both quest files. Stop the private supervisor. Set @kunark_qa_host to the verified private hostname in the same MariaDB session. Apply the transaction and pair skyfire/player.pl and charasis/player.pl with the existing native build. Restart through the private supervisor to rebuild shared memory. No client patch. For immediate rollback after checking for intervening edits, stop private QA, use the same guard with artifacts/realm/progression/rollback.sql, restore both .bak files and rebuild the cache. Never run on shared worlds.

The comparison command is python docs/qa/kunark/check_progression.py artifacts/realm/current artifacts/realm/progression. Version-zero direct routes unchanged. 6,160 Classic definitions matched, 4,001 Kunark definitions checked, 476 of 484 improved. HP increased on 443, mana on 297, Healing Amount on 175 and ATK on 263. Counts overlap. Rehearsed restore and repeat application inside rolled-back transactions. Wrong host token and mismatched item failed closed. Passed 19 regression tests, 32 Skyfire and four Charasis assertions and five catalog checks. Non-GM Virella entered a saved VP profile and camped. No public wiki impact while private. Retain existing refresh drift for separate review.

## In-game acceptance pending

- With a credited non-GM and empty keyring, enter Sebilis from Trakanon’s Teeth and Charasis from Overthere. Use doors 8, 10, 11, 35, 40 and 46 twice after a delay. Expect no key messages, grants or relocks. Ranger Mera events remain.
- Click Skyfire door 135 at level 55 or higher without Ganak’s key or a Cipher. Expect original Peak. Repeat below 55 and without personal credit separately and expect denial. Existing key quests are optional.
- Inspect Venril Sathir legs, Trakanon chest pieces and outdoor dragon shields across tiers. Compare equipment totals and clicks with the manifest. Keep epic completion, resurrection acceptance and encounter balance in the paused backlog.
