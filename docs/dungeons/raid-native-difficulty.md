# Raid instance difficulty candidate

The zone no longer boosts Raid NPC maximum HP at stat calculation, tops off an NPC on Raid spawn, or multiplies outgoing damage in CommonDamage. Melee and spells follow native combat calculations. The existing saved-state loader calls SetHP, which caps an old saved HP value at the current maximum and preserves positive values below it. This change needs a rebuilt zone binary. No database migration or instance reset is required.

## In-game checks

1. Hail the Befallen Instance Keeper and select Raid. Compare skeleton Lrodd and Priest Amiaz with the same NPC type and level in a separate Grind run. Use the same character, gear, buffs, resists and debuffs. Inspect maximum HP, the melee hit range and a matching unresisted spell hit where available.
2. Leave and resume a previously saved Raid after zone unload. Confirm an injured enemy below its native maximum keeps its saved HP and an enemy saved above its maximum resumes at the native cap.
3. In Raid, defeat skeleton Lrodd, Priest Amiaz, the thaumaturgist and Boondin Babbinsbort. Check that defeated spawns stay gone, Gynok Moltor unlocks and the Keeper records the full clear and reward after his defeat. In Grind, verify ordinary respawns.

## Wiki review

The dungeon mode comparison and Change Log cover this candidate. Home, Features, commands, generated item and zone catalogs, and reward values require no change. Publication and player acceptance are pending.

## Verification on November 30

Seventeen dungeon tests passed, including native HP calculations, restored HP, spawn selection, final-boss gating, credit, journal and reward policy. The saved-spawn native fixture also passed. The Docker-backed collation check and full zone build are pending because the Docker API denied access. The wiki built 499 pages and search passed. Fourteen of fifteen wiki checks passed. The remaining check reports the existing missing equipment anchor stock-sympathetic. The October 24 wiki ledger has outstanding source drift.

The development branch had a stale assertion about the order of Hunt awards and dungeon loot preparation. Its test now matches the already-reviewed main branch assertion and the actual death path.

## December 2 main release verification

The release applies the Raid change to GitHub main 8d026af614b1498e8074f2616bb1ae98b98db395. It preserves the newer bag-sort and wiki source. The two native fixtures now model main's Lantern spawn ownership and title callback dependencies.

All 23 dungeon checks and the separate saved-state fixture passed. The SQL collation check ran against the captured instance_list DDL with network-disabled MariaDB 10.11 bootstrap. The other 22 dungeon checks ran through unittest discovery. The main wiki build generated 624 pages and the search suite passed.

The zone binary still needs to be built against the retained bag-sort predecessor and activated on OVH. Docker API access and SSH transport were denied. Direct Git could not resolve GitHub, and the GitHub integration returned HTTP 403 for the explicitly approved repository. Production activation, running worker verification and in-game acceptance are pending.
