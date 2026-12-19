# 0086 - Three-hour tunnel offers

December 19, 2026. Deployed for OVH player testing. Amends [0041](0041-finite-living-economy.md).

The old seven-item pool could fill almost every available copy on each boot.
Use two reviewed lists and rotate the assignment at the world level. A zone
respawn can occur at any time and could otherwise reset finite demand. A random
draw can repeat yesterday's two offers. A fixed stride through each list gives
each trader a new pair and complete coverage in 14 rotations.

Keep the startup rotation. A world timer polls the database once per minute.
The database tests elapsed time under the same lock as a trade. Carry city
stock and remaining quantity across the shared epoch. An open city quote can
expire. Reopen that shop to continue. No scheduler service or zone reset.

Retain character progression on auction, hail and settlement. Scarcer Kunark
stock costs more. With eight scheduled rotations per day, pay a quarter of
the ask and limit each buyer to one copy of each requested item. Confirm
actual platinum flow and progression during [player QA](../economy/tunnel-market.md).
