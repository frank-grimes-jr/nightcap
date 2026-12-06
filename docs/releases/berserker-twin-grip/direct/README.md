# Direct Twin Grip equipment on OVH

On December 6 the server reopened on gameplay revision `778f34be5` with 12 checked zone workers and signed game release `2026120601`. Fully exit EverQuest and press **Play**. Once the AA is trained, equip a two-handed melee weapon in Primary and drag the next one into Secondary. No command or reserved inventory slot is required. [East Commonlands test steps](../../../combat/berserker-twin-grip/README.md#in-game-qa) cover swapping, zoning, refunds and rejection cases. Player acceptance and encounter balance remain open.

## Verification

The release takes the feature from `0741ad97b` on top of production main. The server, client and launcher source trees at promotion matched test `bea291085`. The targeted link reproduced the previous zone and preserved existing Client field offsets. [Build evidence](native-binding.json) · [Prepared image](preparation.json)

The [operator](rollout.py) held deployment and GM locks, checked an empty world, closed admission and verified a stopped PEQ backup. It only used the original migration text to extract read-only checks. No AA rows, ranks or wallet balances needed migration. The new image adds one zone layer to the December 5 image. The operator verified saved state, market rotation, existing AA rows, command access, compiled contracts, cache hashes and unrelated services before reopening. A subsequent check verified the same image and workers, world startup, backup hash and public channel. [Server receipt](deployed.json)

The signed game update changes the proxy, patch catalog and AA description. The existing desktop launcher and starter download remain unchanged. The publisher ran 22 tests, checked 150 origin files and rehearsed the exact update and replay privately. HTTPS verification covered the signed envelope and all 150 assets. [Signature](client-signed.json) · [Rehearsal](client-staged.json) · [Public checks](client-public.json)

The repository updates Equipment, Features, Commands, Multiclass and Recent changes. The 624-page build, seven equipment checks and search tests passed. Home, Combat and numeric catalogs require no change. The October 24 source ledger still requires historical review. Public wiki publication is separate.

## Recovery

The one-shot units and immutable release files stay in the private OVH archive. Use `python -B control.py status` for service logs. The closed recovery path applies only before publication and before any opening attempt. After publication, preserve current player progress and use a higher signed game release for a paired correction. Keep support for existing purchased ranks and equipped offhands. Never replay the December 5 AA removal or restore the stopped dump over newer player activity.
