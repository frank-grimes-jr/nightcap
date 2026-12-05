# Consume Item and RoF2 cooldowns

Candidate source and fixture verification for December 5. Player acceptance is pending.

## Consume Item

After connecting, find the free Consume Item AA under General on any class, including class 17. Place one eligible piece of equipment in Power Source and hold a matching copy on the cursor. Each successful use consumes the front copy, trains the equipped instance and starts five seconds of reuse. Copies contribute their Nightcap reforging values of 1, 3, 12 or 48 base items by quality. Two additional base copies promote a fresh base item. Partial training on the equipped item carries forward. Sacrificing a partially trained donor forfeits that donor's partial progress, as in reforging. Sacrificing a bound donor binds the result.

The equipment and comparison copies must pass the normal class, level, family and training checks. A donor with augment, dye, ornament, evolution or unrelated custom data is protected. On a full or ambiguous cursor queue, or when the saved inventory differs from the zone snapshot, the server declines the feed. A lost commit acknowledgement requires relogging to reload the saved inventory.

On an isolated candidate character in East Commonlands, use a cache-verified four-tier family. A level-50 character eligible for Ember of the First Dawn can use the consecutive IDs 961000–961003. Record the original slot-21 instance, training progress, item binding and ordered cursor queue.

1. Feed base into fresh base, wait five seconds, then feed a second base. Inspect the intermediate percentage with `#itemxp`. Verify exactly one Polished item in slot 21 after the second feed. Zone and relog. Verify its quality and the remaining cursor order.
2. Repeat with a lower-quality donor on a partially trained higher-quality target. Feed a bound donor, then relog and verify the target stays bound. Verify a donor with an augment, a mismatched family, an empty cursor, and a fully trained target leave the items and the reuse timer available.
3. Repeat on a class-17 character and with a target permitted only by the secondary class. Compare an item disallowed by every held class. Verify native gear restrictions and the donor protections before and after reconnect.

The native inventory fixture exercises the authoritative training update. The disposable MariaDB test covers transaction success, replay, queue order, conflicting target or cursor rows, and a late constraint failure after an otherwise valid update. Run `python -m unittest test_consume_item test_item_xp_native test_item_xp_inventory test_item_xp_aa` from `tools/tests` and set `NIGHTCAP_ITEM_XP_AA_DB_TEST=1` to include the isolated database.

## RoF2 clocks

RoF2 has 100 physical reuse clocks per character. Catalogs that fit retain the stable mapping across purchases. Larger held-class catalogs publish idle ranks with an empty clock-group list. An activated family receives its own physical clock while it is running. A displaced rank loses its group before a new owner's button starts a cooldown. The server saves every duration against the family identity.

If more than 100 distinct timers are simultaneously running, the first 100 represented families can display a countdown. The remaining active families report their remaining server wait on use and receive a display clock as one becomes available. Every other idle ability stays available. This only changes packets on the server. The changed Client layout and RoF2 patch encoder require a full matching server build.

1. On a NEC/WIZ/MAG character, inspect three owned positive-reuse hotkeys from different families in an open AA window. Start two and purchase another eligible rank mid-cooldown. Verify only the two used hotkeys dim, their durations remain independent, and the new rank is usable immediately.
2. Zone and relog mid-cooldown. Inspect hotkeys made before zoning and newly dragged hotkeys. Verify elapsed time and that using one family cannot restart or reset the other. Switch out a contributing class and restore it through the supported class route. Verify the projected catalog, ownership and remaining wait.
3. On an isolated test character, install 100 simultaneous independent waits and click another positive-reuse AA. Verify its effect happens once and repeat use reports the server's remaining time. After an earlier wait expires, verify the extra active button acquires its correct remaining countdown. Try a provisioned idle hotkey throughout. Check matching purchases, spell interruption, inventory-action failure, and manual reset.

The native cooldown suite exercises purchase, completion, expiration, relog, class remapping and 102 concurrent deadlines. The wire fixture executes the full RoF2 AA encoder with and without prerequisites and effects. The pinned client fixture verifies readiness and hotkey eligibility, including an empty group list with positive reuse. A player must still verify that an already-dragged hotkey refreshes promptly when the server republishes its rank. Run `python -m unittest test_aa_cooldown_identity test_aa_clock_wire test_quick_buff_hotkey_native` from `tools/tests`.
