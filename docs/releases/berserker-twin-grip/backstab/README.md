# Twin Grip Backstab on production · December 12, 2026

Main gameplay commit 29b9480d4fb79d623e760fdc7097af7536c2e609 carries the Backstab change from test 36adfb075, integrated after personal progression and the 390 dungeon socket updates. Fully exit EverQuest and press **Play** for signed game 2026121201. Existing ranks work. [Player checks](../../../combat/berserker-twin-grip/README.md#backstab-button) remain open, including visible submission, cooldown, frontal attacks and encounter balance. This release changed production only. The wiki sources were updated separately from the public wiki.

## Pair and evidence

- [Native proof](native-binding.json) reproduces the socket release zone and changes only the special attacks object out of 145 link inputs. The earlier test build used a different predecessor. Keep the current world, shared memory loader, caches, scripts and AA rows. No SQL migration.
- [Signing](client-signed.json) and [private rehearsal](client-staged.json) record the pre-publication state. The update changes the proxy, the 132-site catalog and AA description 50016. The publisher passed 22 tests and two isolated publication passes. [Public HTTPS verification](client-public.json) checks the signature, all 150 files, launcher controls, history and DLL pairing against the shipped key. The first run timed out reading the unchanged spells file. A full rerun with a longer per-file timeout verified 300,804,509 bytes.
- [Preparation](preparation.json) binds the isolated image to the release bundle. [Production verification](deployed.json) confirms the new zone, all 12 workers, signed channel, backup, unchanged supporting services, progression, Lantern, caches, 51 schema and 671 content checks. Admission stayed closed for the stopped backup, character checks, boot, market rotation and client switch. Check the receipt for the UTC completion time.

## Player documentation

The 625-page wiki build, search tests and seven equipment checks passed. Combat, Features and Recent changes cover the new button and damage modifiers. The review found no further changes to home, commands, equipment rules, class eligibility or numeric catalogs. The October 24 source ledger still has an outstanding review backlog. Public wiki publication remains separate.

## Operations and recovery

The private release stage is /mnt/archive/nightcap-releases/twin-backstab-20261212. The [controller](control.py) and [one-shot operator](rollout.py) are specific to this rollout. Use status or receipt for observation. Do not replay activation. The backup under /mnt/archive/twin-backstab-stopped-20261212 contains private data and stays off Git.

Before opening and only with the predecessor channel intact, recover-closed can restart the pinned previous image behind closed admission. Verify player and market state and confirm the previous pair before reopening. After publication, use a higher signed release for corrections with a matching zone. Never overwrite the channel with an older generation, restore a stale database over player progress, remove owned AA rows or stop individual zone workers.
