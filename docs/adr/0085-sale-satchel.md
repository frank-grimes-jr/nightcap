# 0085. Restrict bulk sales to a Sale Satchel

## Decision

Use one 200-slot LORE bag as the player's explicit selection. Since December 19, the first general
inventory slot opts into NPC loot collection. Keep sorting, non-loot grants
and all other positions manual. Retain existing supply protections. A native
merchant popup lists the physical count, slots and server payment. Recompute
the quote after one affirmative response within 30 seconds. One guarded
transaction writes the exact sold rows to receipts, removes them and credits
the wallet.

## Why

Moving the old button alone still exposed every carried item through chat.
A prompt on ordinary inventory still made an accidental approval expensive.
The dedicated bag keeps the set small enough to inspect even when many bags
are full. The first slot trades manual selection for convenience.
The satchel reduces contents weight by 100% in any slot. Keep one-copy LORE,
confirmation and stale-quote rejection. Players can protect valuables by
moving them out before selling or by carrying the satchel in another slot.
