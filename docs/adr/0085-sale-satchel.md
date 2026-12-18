# 0085. Restrict bulk sales to a Sale Satchel

## Decision

Use one 200-slot LORE bag as the player's explicit selection. Protect automatic
loot and sort destinations, and retain existing supply protections. A native
merchant popup lists the physical count, slots and server payment. Recompute
the quote after one affirmative response within 30 seconds. One guarded
transaction writes the exact sold rows to receipts, removes them and credits
the wallet.

## Why

Moving the old button alone still exposed every carried item through chat.
A prompt on ordinary inventory still made an accidental approval expensive.
The dedicated bag keeps the set small enough to inspect even when many bags
are full. The tradeoff is one general slot and manual sorting by the player.
Zero weight reduction and a single copy preserve the value of normal bags.
