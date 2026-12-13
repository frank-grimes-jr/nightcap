# LocalDev AA reconciliation, December 13, 2026

Production was read only. Both hosts remain Classic with level and XP caps of 50. No Kunark test build or new AA design was deployed.

Rehearsed on an isolated LocalDev clone. Applied custom-forward and pool-forward in docs/releases/thj-aa-completion, server-mods/sql/2026-12-05-dimensional-armory.sql and docs/releases/berserker-twin-grip/aa-forward.sql in order. Paired quests/global/global_player.lua and plugins/multiclass.pl with production. Locked empty world, stopped cleanly and verified gzip and dump completion. Quest staging initially failed on root-owned directories. Verified both originals and database digests again, then atomically replaced the files preserving ownership and modes. Recreated only the game service. Healthy with one world, one login, one UCS and 12 zones, zero restarts and world open.

- Extracted identical rank tuples from both running zones. LocalDev moved from 1,845 ranks in 489 families to 2,112 in 574. World, zone and shared_memory hashes match production.
- Equal AA definitions (1,578), ranks (6,681), prerequisites (2,514), effects (9,768), referenced spell IDs/names (2,191) and seven rules. SQL includes unavailable ranks. Ancient Attunement retains mask 131071.
- Unchanged digest of 211 ownership rows, AA balances and inventory, class slot, spell and discipline checksums. Only spell duration formulas 11069 and 11070 changed. The production spell cache matches. Local item cache preserved 324,798 records and added ring 990055, matching the AA-only rehearsal.
- Six unrelated Ascended inventory clicks remain different on 610147, 610150, 610215, 610338, 610364 and 610366. The November 25 migration reproduced the production cache in isolation only. Excluded from activation.
- E:/Nightcap_QA matched all 150 signed files at 2026121201 and retained loopback. Separate active player client left untouched. No public wiki impact as production behavior did not change.

## Recovery and QA

Private receipts in E:/EQ_Local_Dev/_worktrees/kunark-catalog-20261212/artifacts/aa-parity include activate.log, resume.log, warm.log, after/ and quest preimages. Backup E:/EQ_Local_Dev/backups/peq_20261213_aa_local_pre.sql.gz SHA-256 20d082e41231138def961b5b9087443d6469f3a32c48cb2c5f80e91d45c59f82. Compose image b1207f97caf2 replaces 5fa16f6b21f6. For recovery lock and drain, stop game, take fresh backup and reconcile later purchases per docs/releases/thj-aa-completion/ops/CONTENT.md. Restore paired image, quests and compatible content, rebuild caches and verify before reopening. Never overwrite subsequent progress with the stopped dump.

Pending launcher health and in-game QA on Local Development Server in Plane of Knowledge. Reconnect with a level 50 secondary Magician. Verify Dimensional Armory grants once, the ring opens pet equipment and points survive relog. Check Twin Grip visibility with and without Berserker, the level ceiling and denial of Kunark access.
