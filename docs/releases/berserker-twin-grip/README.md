# Twin Grip production release

## December 12 Backstab on production

Fully exit EverQuest and press **Play** for signed update 2026121201. The [paired release](backstab/README.md) fixes the normal button for trained Rogues and increases the Twin Grip two-handed piercing bonus to 40%. [Player checks](../../combat/berserker-twin-grip/README.md#backstab-button) remain open. The sections below record earlier releases.

## December 6 automatic Dual Wield

The [automatic Dual Wield release](dual-wield/README.md) now supplies the Monk skill cap at the player's level for an equipped pair and selects separate hand animations. It keeps higher skill. The December 6 release used signed game 2026120602.

## December 6 direct equipment

The [paired zone and client rollout](direct/README.md) enables drag-and-drop equipment. Fully exit EQ and press **Play**. The original command is an optional fallback. The following sections document the initial AA release.

Gameplay source `de5575c38` promotes the level 1 Berserker AA from tested revision `ff152259f`. The integration uses production main `9f7604567`, including the rounded item contracts. The [playtest guide](../../combat/berserker-twin-grip/README.md) includes the equipment, class-release and combat checks.

## Verified on December 5, 2026

OVH reopened on the rounded-items baseline with 12 zone workers running the Twin Grip zone. The production check verified the level 1 rank, its 9-point price, player access to `#twingrip`, the saved-state checks and the signed game channel. Fully exit EverQuest and press **Play** to receive release `2026120502`. The player equipment and encounter checks remain open.

[Server receipt](ops/deployed.json) · [Native build verification](ops/native-binding.json) · [Public client verification](ops/client-public.json) · [Rollout and recovery procedure](ops/README.md)

## Server and client pairing

The change pairs the zone executable with [family 30205 and rank 49984](aa-forward.sql) and RoF2 description ID 50016. The AA costs 9 points and requires Berserker in a held class slot. The signed client changes `dbstr_us.txt`. The zone registers `#twingrip` at player access. The predecessor world, shared-memory loader, item cache and spell cache are compatible with this zone.

## Recovery after use

Keep the grip-aware zone available while characters own the rank or have a two-handed weapon in Secondary. A player can remove the offhand out of combat by emptying the first general inventory slot and typing `#twingrip`. Refunds and class release use the server's inventory reconciliation and require room to return the same item instance. Verify the item's inventory location, augments and evolving-item state, and verify the wallet and ownership together.

If production needs repair after admission opens, take a fresh inventory of owners and equipped offhands. Use a paired forward repair that preserves activity since deployment. The stopped backup is release evidence. Any plan to retire the AA must account for every affected offhand and earned point before selecting an older binary.
