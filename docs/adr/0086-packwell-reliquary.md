# 0086. Packwell's Reliquary and character discoveries

December 18, 2026. Live on OVH December 19. Player acceptance pending.

## Decision

Use one physical 40-slot click-item bag. Keep the ordinary container for
moving items and a dedicated native screen for shortcuts and collection.
A character can save an item in Favorites and any of four loadouts.
Store these preferences with the first discovery of the item's verified
base family. The Journal and Relic Hunts read the same records. Opening
or refreshing the window registers eligible contents without an item
hand-in. Thresholds and completed trails grant cosmetic titles only.

## Consequences

A shortcut can survive selling or consuming an item. It becomes usable
again only with a matching physical instance in a carried Reliquary.
At activation the server rechecks the slot, ID and serial and delegates
one click to the standard handler. This keeps normal charge, cast and
reuse rules. Cooldowns count down from a server snapshot. Refresh after
external changes. Keeping loadouts as lists avoids automatic buff chains.

The Reliquary always requires manual placement. In the first general
slot, the Sale Satchel can collect corpse loot. The Reliquary rejects
bulk exchanges because that path removes multiple items before insertion.
Only the Sale Satchel is eligible for Sell All. See [operations and
QA](../ops/packwell-reliquary.md) for the paired release and recovery.
