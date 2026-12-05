# Raid instance difficulty

The zone no longer boosts Raid NPC maximum HP at stat calculation, tops off an NPC on Raid spawn, or multiplies outgoing damage in CommonDamage. Melee and spells follow native combat calculations. The existing saved-state loader calls SetHP, which caps an old saved HP value at the current maximum and preserves positive values below it. OVH received the rebuilt zone on December 2. No database migration or instance reset is required.

## In-game checks

1. Hail the Befallen Instance Keeper and select Raid. Compare skeleton Lrodd and Priest Amiaz with the same NPC type and level in a separate Grind run. Use the same character, gear, buffs, resists and debuffs. Inspect maximum HP, the melee hit range and a matching unresisted spell hit where available.
2. Leave and resume a previously saved Raid after zone unload. Confirm an injured enemy below its native maximum keeps its saved HP and an enemy saved above its maximum resumes at the native cap.
3. In Raid, defeat skeleton Lrodd, Priest Amiaz, the thaumaturgist and Boondin Babbinsbort. Check that defeated spawns stay gone, Gynok Moltor unlocks and the Keeper records the full clear and reward after his defeat. In Grind, verify ordinary respawns.

## Wiki review

The dungeon mode comparison and Change Log cover this release. Home, Features, commands, generated item and zone catalogs, and reward values require no change. Publication and player acceptance are pending.

## Verification on November 30

Seventeen dungeon tests passed, including native HP calculations, restored HP, spawn selection, final-boss gating, credit, journal and reward policy. The saved-spawn native fixture also passed. The Docker-backed collation check and full zone build are pending because the Docker API denied access. The wiki built 499 pages and search passed. Fourteen of fifteen wiki checks passed. The remaining check reports the existing missing equipment anchor stock-sympathetic. The October 24 wiki ledger has outstanding source drift.

The development branch had a stale assertion about the order of Hunt awards and dungeon loot preparation. Its test now matches the already-reviewed main branch assertion and the actual death path.

## December 2 main release verification

The release applies the Raid change to GitHub main 8d026af614b1498e8074f2616bb1ae98b98db395. It preserves the newer bag-sort and wiki source. The two native fixtures now model main's Lantern spawn ownership and title callback dependencies.

All 23 dungeon checks and the separate saved-state fixture passed. The SQL collation check ran against the captured instance_list DDL with network-disabled MariaDB 10.11 bootstrap. The other 22 dungeon checks ran through unittest discovery. The main wiki build generated 624 pages and the search suite passed.

## OVH deployment and subsequent release

On December 2 at 9:12 p.m. Eastern, all 12 production workers matched the Raid binary built from main commit `ad375c13`. Admission was open with zero restarts and zero recorded native, quest or database errors. [Raid deployment summary](raid-native-release/verified-summary.json)

The December 4 Heroic STR and shield AC build reproduced that same Raid binary as its predecessor. The subsequent production verification at 7:20 a.m. Eastern recorded 12 healthy workers on the new binary. Manual encounter and balance acceptance remain open. [AC build](../combat/heroic-shield-ac/production/build.json) and [production verification](../combat/heroic-shield-ac/production/production-verified.json)
