# December 6 correction integration

The dedicated integration branch merges clean feature `0d9fc8ec` into dev
`0741ad97`. It retains dev-only capacity code, previews and historical receipts.
Eight documentation/wiki conflicts replace superseded Twin Grip candidate text
with current deployment evidence and preserve the narrow rounding candidate.
The native source tree is identical to the clean feature. The full dev tree is
not a production build or a deployment candidate: its additional changes remain
outside the clean feature/main route.

All 57 scoped tests pass with no skips; generated bootstrap and staged whitespace
checks pass. See `dev-integration.json` for counts and the complete dev-only diff.
No runtime, client, database, public wiki or remote branch changed in this step.

## Exact in-game QA after an authorized test installation

1. On Palwar, compare a Normal item, an upgraded item and an augment against the
   recorded pre-December-5 definitions. AC, ordinary attributes and all heroics
   must match those originals. Normal equipment must retain all original stats.
2. Check upgraded Hunt, Dungeon and Lantern rewards and socketed augments. Only
   positive HP, mana, Healing Amount and Spell Damage round upward to five;
   weapon damage/delay, effects, percentage bonuses and sockets stay unchanged.
3. Reconnect and zone with the same loadout. Verify quantities, ownership,
   sockets, item training and saved Twin Grip weapons are unchanged.
4. With identical buffs and AAs, compare fast heals and Greater Healing under
   ordinary combat, then Nagafen in soldungb and Cazic-Thule in fearplane. Record
   healing, mana use and survival; Greater Healing's spell definition is unchanged.

These checks remain open; automated source and native receipts do not replace
player acceptance or certify the entire historical dev branch.
