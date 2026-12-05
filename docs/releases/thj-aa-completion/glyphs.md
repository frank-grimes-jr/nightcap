# Purchased glyphs

The thirteen archived glyphs have one charge each. A successful activation consumes one charge at the originally purchased rank price. Repurchase costs the same number of points, and the previous use's family cooldown still applies.

| Price | Glyphs |
|---:|---|
| 3 | Dragon Scales, Draconic Potential, Destruction |
| 4 | Arcane Secrets, Courage, Stored Life, Frantic Infusion, Angry Thoughts |
| 5 | The Master, Lost Secrets, Genari Might, The Cataclysm |
| 25 | Indeterminable Reward |

Frantic Infusion targets eligible owned pets and consumes one charge when at least one eligible pet accepts the buff. Other glyphs target the caster. Indeterminable Reward is the original point sink. Its native rank description tells the player the glyph has no gameplay effect. Successfully completing that cast spends the charge. All other rejected deliveries, including a rejected cosmetic cast, take the rejection path.

## Custody and recovery

The server checks the spell, target, casting slot and whether the player activated the AA before charging. Interrupts, procs and triggered child effects cannot consume the parent's charge. A successful purchase loads one charge on relog. Consumption removes the earned row and transfers its original point price to expended AA.

The server first commits the charge to MariaDB, then runs the spell. If the debit fails or the commit acknowledgement is lost, the server skips delivery. On reconnect, a rolled-back debit leaves the purchased charge available. A committed debit can leave the charge spent without a visible effect. A zone process crash between debit and effect has the same outcome. The server does not replay the world effect.

If the spell returns a definite rejection, the server attempts to restore the charge and unwind only that family's expended price. It preserves intervening changes to other families and the player's wallet. Restoration refuses a conflicting purchase of the same family or unexpected stored wallet or ownership changes. If restoration fails or its acknowledgement is lost, AA mutations are locked for the session. Reconnect to load the actual saved state. A committed restoration shows one charge. A rolled-back restoration leaves the charge spent and requires a GM review if the player reports lost points. A process crash during an effect or after a rejection can likewise require review. Reconcile character AA ownership, expended points and observed buff state before applying a player-specific remedy.

## Verification

Run `python -m unittest test_glyph_charges.GlyphLifecycle` from `tools/tests` with `tools` on the Python path. The fixture executes the actual purchase gate and ownership mutation, interruption guard, paid-delivery and compensation methods, and the completion and clock conditions for every glyph. It injects failures before and after simulated commits, including unknown debit and restoration acknowledgements. The isolated database rehearsal executes the repository's canonical mutation statements against InnoDB, including a late constraint failure after charge removal for every family. Run `test_glyph_charges.GlyphMySQL` with `NIGHTCAP_ITEM_XP_AA_DB_TEST=1` for this test.

In an isolated candidate zone, buy Dragon Scales and Frantic Infusion at their listed price. Verify relog preserves the charge, a failed pet target preserves Frantic Infusion, and a successful cast removes the charge after relog. Repurchase while the first use is cooling down and try to activate twice. Check every pet in a mixed multiclass roster. Use Indeterminable Reward once and verify the 25-point expense and native presentation. Repeat the accounting with an ordinary self buff blocked by stacking. Full RoF2 player acceptance is pending.
