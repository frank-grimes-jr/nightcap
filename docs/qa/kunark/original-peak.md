# Original Veeshan’s Peak and Kunark equipment

## December 13, 2026 · Private Kunark armor and keyless travel

[Installed QA changes](progression.md) supersede the original Peak key checks. Improved 476 definitions across class armor and pre-Peak rewards. Pair the guarded progression migration, both player scripts and rebuilt item cache. Shared Classic remains locked at expansion 0. Keyless traversal and equipment acceptance are pending.


December 13, 2026. Installed on the isolated workstation realm only. Supersedes the Peak selection in the [initial equipment sample](equipment.md). No shared server rules, player rows, custom quests or Classic stats changed. The formal release validator stays closed.

## Balance decision

Keep Classic unchanged. On Ascended legs whose lowest listed source was 51+, excluding the Peak, Classic’s nine definitions had median HP 60 and AC 30. The 18 Kunark definitions had median HP 0 and AC 48. Zero counts as zero here. The median healing among positive values in the separate 56+ sample was 25 in Classic and 15 outside the Peak in Kunark. Mixed class masks, item selection and existing click effects prevent interpreting these data as character power. Preserve earned gear while checking specific sidegrades, useful roles and eventual full loadouts.

## Changes on the private copy

- Set the two stock spawn condition defaults to VeeshanOld 1, VeeshanNew 0. The old set has 98 placements and 18 NPC types. Phara Dar 108510 uses level 66 and base HP 191,500. The alternate 108048 is inactive. The Peak has 55 tiered base drops in this static sample. Preserve both sets for a later era decision. Do not run them together.
- Skyfire door 135 recognizes Emperor Ganak’s 20884 or its keyring entry only at expansion 1. Existing Cipher keys 69311 and 69312 and the staff route retain their checks. This uses the stock Skyfire player script with a scoped additional check. Preimage SHA256 c334ffe73fbfae01c04846bb7a5606e9ec3de91b31c237578d024b9155537768. No changes to globe events or hand-ins.
- Assigned existing healing, spell damage, cast time and mana focuses, plus passive regeneration, mana regeneration and attack. The 45 families span Normal, Polished, Exalted and Ascended. All lacked previous focus and worn effects and none appeared in the Classic direct-loot sample. Clicks and procs stay intact. These are shared item definitions, so alternate sources and existing inventory still require preflight before any promotion.
- Added a type-22 socket to 18 chest families across four tiers. Nine individually LORE chest trophies use the existing single active trophy position and displace another trophy or Hunt augment. The two migrations and common and zone headers are paired. Extend the incoming receipt bitset through 963228 without treating unallocated gap IDs as trophies. The shared loader preserves individual LORE despite Items:DisableLore. No new triggered powers or shared timers.
- Prototype tuning uses one independent 20% table probability per boss, with a guaranteed single item on a successful roll. Actual kills, rare drop frequency, sockets and cap interactions require game QA. No other NPC type shared these nine loot tables at installation. This table-based implementation is for private evaluation. Verify instance-specific and managed raid handling before any promotion. The original Peak and new sockets are scoped by installation rather than automatic era reversal.

| Level | Boss | Trophy | Added stats |
|---|---|---|---|
| 55 | Venril Sathir | Sathir’s Bloodstone | 50 HP, 10 ATK |
| 55 | Trakanon | Trakanon’s Heartscale | 75 HP, 10 AC |
| 55 | Talendor | Talendor’s Ember | 50 mana, 10 healing, 10 spell damage |
| 60 | Silverwing | Silverwing’s Mercy | 75 mana, 15 healing |
| 60 | Phara Dar | Phara Dar’s Aegis | 100 HP, 10 AC |
| 60 | Xygoz | Xygoz’s Dream | 75 mana, 15 spell damage |
| 60 | Druushk | Druushk’s Fury | 50 HP, 15 ATK |
| 60 | Nexona | Nexona’s Twilight | 50 HP, 50 mana, 5 healing, 10 spell damage |
| 60 | Hoshkar | Hoshkar’s Ward | 75 HP, 5 AC, 10 healing |

## Verification

| Ascended direct drops with a focus or worn effect | Before | After |
|---|---:|---:|
| Minimum NPC level 56+ outside the Peak | 7/114 | 22/114 |
| Venril, Trakanon and Talendor combined | 4/44 | 32/44 |
| Trakanon | 0/16 | 13/16 |
| Original Peak only | 4/55 | 18/55 |

The original Peak comparison uses the restored loot set for both columns. The current audit covers 1,046 base IDs and 4,001 definitions. See artifacts/realm/current/Kunark-gear.html, Kunark-gear.csv, the parent directory’s Trophies.csv, zone-summary.csv, Kunark-routes.csv and kunark-native.json. The unnumbered report in the parent directory predates the switch. Reproduce with python docs/qa/kunark/check_original_peak.py artifacts/realm, perl tools/tests/kunark_vp_door.t ./server-mods/quests/skyfire/player.pl and the raid augment, Kunark and personal progression regression suites. The private run passed 26 regression tests, 21 door assertions and five report checks. No owner acceptance or public release. Wiki review remains required before any public announcement.

A real headless Hailstone login confirmed normal creation, seeded level-60 entry to zone 108 on the private realm, a valid zone profile and camp by non-GM Virella. This fixture used a seeded position and task credit. The door and full quest chain still need a physical walkthrough. Default-condition joins verified 108510 eligible and 108048 excluded. These are not boss kills. Both shared server readbacks remained era 0 with both caps at 50.

## Quest route review

The default-condition scan across all 26 zones found 7,018 placements, 3,231 zone and NPC-type pairs, 456 local Perl/Lua files and 376 NPC-type matches by name or ID. Matches are candidates only. Global scripts, timers, conditions, faction and actual hand-ins remain separate checks. No missing-file count should be inferred from unscripted NPCs.

| Step | Confirmed data or script route |
|---|---|
| Obulus | Pained soul in Trakanon’s Teeth, rotting skeleton in Dreadlands and Ssolet Dnaas in Warsliks Woods for Burnished Wooden Stave 6353. Take 19956–19958 to Slixin Klex in Burning Woods. |
| Jarsath | Bloodgill marauder, ancient Jarsath and Swamp of No Hope ground spawn. Bring 19959–19961 to Xiblin Fizzlebik in Timorous Deep. |
| Kylong | Kaesora ground spawn, Verix Kyloxs remains and Niblek in Chardok for a Black Sapphire and Ruby. Bring 19962–19964 to Professor Akabao in Lake of Ill Omen. |
| Peak | Emperor Ganak in Trakanon’s Teeth takes Trakanon’s Tooth 7276 plus 19953–19955 for 20884. Check Skyfire entry, keyring reuse and rejection without key in the client. |
| Other keys | Ganak grants 20883 for 19951 and 19952. The sampled Trakanon and Overthere doors to Sebilis and Charasis both have zero keyitem and lockpick. Trace zone-point and script enforcement before deciding whether keys should be mandatory. No change to those doors. |

## Operations and pending work

Use only the two private SQL files in gear then peak order, private hostname guard, cold game, backup and rehearsal. The active QA data already contains these changes. Never replay blindly. Rebuild world, zone and shared_memory with the paired headers, retain the verified Plane of Hate catalog, install the Skyfire file and regenerate the shared cache under the private supervisor. No client patch. Backup of previous binaries and Skyfire file is under /tmp/pre-gear on the QA container. After play preserve earned state and reconcile awarded items before reverting. The pre-play rollback fragment is not a post-play recovery plan.

Next review key enforcement, faction and alternate acquisition paths, then inspect focused casts, gear and augment restrictions together. **Backlogged on owner request** — item 6, all-class epic completion, connected resurrection acceptance and encounter combat balance. Do not restart that batch without direction.
