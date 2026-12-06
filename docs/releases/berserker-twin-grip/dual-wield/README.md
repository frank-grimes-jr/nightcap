# Automatic Dual Wield for Twin Grip on OVH

On December 6, 2026, production reopened on gameplay revision feb854323 with 12 verified zone workers and signed game release 2026120602. The promoted combat code matches test 7cd49172d. The change applies to existing owners with an eligible pair. It leaves saved skill values and ordinary one-handed eligibility alone. Fully exit EverQuest and press **Play** for the new AA description. No repurchase is needed.

A level 2 character without higher skill gets 21 successful rolls out of 375. With a five-second offhand and no haste this averages one round per 89 seconds. Each round can miss. Equal-delay animations may coincide. The [player checks](../../../combat/berserker-twin-grip/README.md#player-checks-for-this-change) cover the two arms, combat messages, zoning, class changes and refunds. Visual and encounter acceptance remain open.

## Release evidence

The [targeted zone build](native-binding.json) reproduced the running binary from 144 retained link inputs and replaced only the combat object. The 17 focused checks included every offhand roll at levels 1–50, all nine weapon-type pairs, higher skill, ordinary weapon animations, Paladin grip, multiclass skill progression and MariaDB inventory persistence. Five combat, AA and animation checks passed again on the promoted checkout.

The initial preparation stopped before maintenance because the world identity probe encountered a process permission error. Two subsequent world identity checks passed. The unchanged preparation ran again in a separate one-shot unit with its own log. The [prepared image](preparation.json) passed the image, dependency and native content checks. The [deployment operator](rollout.py) checked for an empty world, closed admission, took a stopped PEQ backup and verified its integrity. Before reopening, it checked saved state, market rotation, caches, service identities, worker stability and the new channel. Independent verification checked the running image, backup, workers, all 50 Monk Dual Wield caps and the unchanged content contracts. [Server receipt](deployed.json)

The signed update changes only the Twin Grip description in dbstr_us.txt. The existing client DLL and catalog remain paired. The publisher checked all 150 origin files, passed 22 tests and rehearsed publication and replay against a separate copy. Public HTTPS verification covered the channel and all 150 assets. The launcher and starter stayed unchanged. [Signature](client-signed.json) · [Rehearsal](client-staged.json) · [Public verification](client-public.json)

The repository updates Combat, Features, Equipment, Multiclass and Recent changes. The 624-page build, seven equipment checks and search tests passed. Commands, home and numeric catalogs needed no change. The historical October 24 review backlog remains open. No public wiki update was made.

## Recovery

Keep the private archive, prepared image and stopped backup for diagnosis. Check the activation status and the separate prepare-retry log. Once players have been readmitted, preserve subsequent activity. Use a new signed generation and a compatible zone for any correction. The December 5 migration and AA removal procedures do not apply to this release.
