# Classic balance player checks

Status: installed and verified on LocalDev and production; player acceptance
is open. Exact deployment receipts are linked in `release-status.json`.
Use a test character or earned legal equipment; record level, classes, actual AA
spend, gear quality, augments, HA/SD/hSTR, focuses and combat log.

1. On a level-50 Paladin/Warrior, compare Minor Healing, Light Healing and Greater
   Healing at the same gear and AA state. Greater Healing must not lose strength.
   With positive Heal Amount, Light should improve over its prior floor. Confirm
   ordinary spell recovery, mana cost and interruption behavior.
2. Compare an unfocused healing set with earned Spell Haste II/III, Improved Healing
   and Mana Preservation equipment. In Lower Guk against a ghoul savant and Solusek B
   against ordinary fire giants, record completed/interrupted casts, healing and
   mana over a fixed window. Strongest eligible focuses apply; duplicates must not
   multiply their benefit.
3. Equip Normal then upgraded stock gear, including Savant's Cap, Bloodstained Tunic,
   Golden Efreeti Boots, class armor and verified crafted alternatives. Check item
   links and Inventory totals against the final item manifest. Existing focus,
   click/proc, restrictions, socket contents and custom reward values must remain.
4. At level 50, compare legal Healing-scale and Dodging-scale raid loadouts. Check
   one legal raid chest augment, ordinary sockets, aggregate HA/SD caps, defensive
   effects and mana endurance. Repeated Dodging effects must retain strongest-effect
   stacking. Verify sympathetic healing triggers once and Paladin on-hit healing
   remains functional; record their separate combat-log events.
5. Compare shield, two-handed, dual-wield, backstab and bow setups at matched gear
   and AA budgets. Record normal hits, criticals, combat skills, procs and spell
   damage separately. Use the final documented physical changes and expected values;
   do not assume all skills share the weapon multiplier.
   On a Paladin with held Warrior, verify trained Kick actually makes an attack
   and shares its ordinary cooldown with Bash. On a legal character with held
   Berserker, verify Frenzy can make its normal extra rounds regardless of primary
   class. Releasing the relevant class must remove its access; Monk timers remain
   separate under their existing rules.
6. Attempt earned pre-boss builds against Nagafen in Solusek B and the selected
   current Plane of Fear/Hate/Sky encounters. Exclude the boss's own rewards for
   first-kill checks. Record deaths, timeouts, adds, fear/stun, casting failures,
   resources and kill time. Custom encounter definitions must remain unchanged.
7. Reconnect and zone with an augmented/upgraded item. Verify saved inventory,
   Item Attunement, forging and new drops retain the same authored stats. Confirm
   that unchanged custom gear and later-era definitions remain unchanged.

These checks establish player acceptance only when actually performed and recorded.
Native fixtures and deployment stability do not substitute for them.
