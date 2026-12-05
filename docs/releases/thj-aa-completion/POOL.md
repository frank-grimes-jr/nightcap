# THJ AA rank and combat candidate

The December 5 policy adds 265 content ranks. With the existing native Item Attunement rank, the candidate has 2,111 ranks across 573 families. The table counts include special grants and charge purchases. The pinned archive is the 566-family THJ builder captured October 19. The five new AA definitions are in the [custom catalog](../../../config/thj-aa-custom-catalog.json).

## Availability and acquisition

| Families | Behavior |
|---|---|
| Previously deferred or blocked combat lines | Restore the archived depth of 30 families. Reachable native prerequisites stay in place. Remove the unavailable Alaran language dependency on the selected ranks. Frenzied Swipes retains Feral Swipe. Hastened Celestial Hammer and Illusions of Grandeur require the available sixth rank of their respective prerequisite. |
| Burst of Power | Bard and Beastlord get the original two ranks of family 3837. Each costs eight points and raises the Triple Attack skill cap by five. Other families with this name keep their own release policies. |
| Short rank chains | Warder's Alacrity 11, Elemental Alacrity 11, Mystical Attuning 25, Hastened Deftdance 4, Volatile Mana Blaze 3, Hastened Savage Spirit 9, Companion's Agility 6, Harm Touch 11, Lay on Hands 12, Hunter's Attack Power 26, Chameleon Strike 2. |
| Mystical Attuning | Add twelve archived 100-point ranks to the existing thirteen native identities. Rank 25 grants 25 additional buff slots. At level 50 this gives 40 before other slot modifiers, within the 42-slot RoF2 long-buff limit. |
| Lay on Hands | The archive's twelfth entry names native rank 17, spell 16028. Use that spell at Nightcap rank 12. Preserve native IDs and ordinal links for all earned and dormant ranks. |
| Hunter's Attack Power | Preserve the three previously available free ranks. Newly opened ranks use their archived prices. If a historical character already owns more than three free ranks the forward migration stops and requires a player-specific spend audit. |
| Mastery of the Past | The six ranks of active family 150 cover the archived no-fizzle thresholds at spell levels 54, 56, 58, 62, 64 and 66. The three new ranks cost five points each. |
| Combat Fury and Veteran's Wrath | The shared, Rogue and Ranger families each offer six ranks of the same all-skill critical chance modifier. The values are 15, 40, 75, 146, 172 and 198 percent of base critical chance. A multiclass character uses the highest eligible Fury rank for both the effect and the six-rank Veteran's Wrath prerequisite. Duplicate family ranks remain earned and retain their original prices and refund identities. |
| Abundant Healing | Rank 1–5 proc chances are 1/3/5/7/9 percent on qualifying beneficial instant spells. The spell-level range is 30–75. Existing mana, spell and casting restrictions apply. |
| Charged glyphs | Thirteen archived one-charge glyphs retain their positive native prices, charge consumption and repurchase path. The compiler accepts only the named families in the charged-exception list. |
| Special grants | The 34 named exceptions retain their native grant-only flag. Quest, expansion, account and race eligibility belong to the grant route. Ordinary AA purchases continue to reject them. |

Separate historical AA definitions can have the same name. The pool generator verifies every requested depth and refuses an increase to an unrelated family. The purchase policy on Mastery of the Past continues to handle its class-specific prerequisite.

## Coverage by class and rank

The [coverage ledger](coverage.csv) reconciles all 2,085 archived rank records across 566 families. Six families map to equivalent or newly allocated identities. The archived Hastened Rampage excerpt starts at ordinal two. The final Lay on Hands entry is preserved through the twelfth native purchase. Thirteen grant-only families have builder entries without corroborated THJ acquisition instructions. Their ranks stay unavailable. Recheck the ledger with `python tools/audit_thj_aa_completion.py --check`.

Nineteen families gain additional classes while retaining earlier class access. Druid gains Pet Discipline, Suspended Minion, Persistent Minion, Pet Affinity, Companion's Alacrity, Summon Companion, Companion's Durability and Companion's Agility. Bard gains Pet Affinity, Ingenuity and Extended Ingenuity. Warrior gains Fearless. Rogue gains Strikethrough. Warrior, Monk and Berserker gain Steadfast Will. Paladin, Ranger, Shadow Knight, Monk, Bard, Rogue and Beastlord gain Veteran's Wrath. Beastlord gains Twincast and Group Shrink. Necromancer, Wizard, Magician and Enchanter gain Twinproc. Necromancer and Beastlord gain Second Wind Ward. Berserker gains Subtle Blows. Enchanter Pet Discipline and Wizard Destructive Fury use existing class-specific identities.

## Combat calibration for Classic

THJ's archive gives dated rank counts, costs and some effect values. The following values are Nightcap balance decisions.

- Finishing Blow, Headshot, Anatomy and Decapitation on an ordinary NPC at or below the attacker's level use an AA damage ceiling. The percentage is two plus one per 10,000 points of native damage, capped at fifteen. The hit is bounded by that percentage of both target maximum HP and attacker level squared, with a one-point minimum. Raid targets, rare spawns, player characters, bots, owned and swarm pets receive zero from the player's AA execute contribution. Normal qualifying attacks, item and spell bonuses use their existing paths. Finishing Blow also requires its native low-HP condition.
- At level 50 against a 1,000 HP ordinary target, a 32,000-point Headshot contributes up to 50 damage. A 60,280-point Headshot contributes up to 80. Decapitation's native 153,514 yields up to 150. The limits apply separately to the triggered effects and preserve hostile-NPC spell behavior. Earned Anatomy can work below the legacy base-Assassinate level.
- Warlord's Tenacity uses the same level factor for bonus HP, initial healing and periodic debt. At level 50 its sixth rank supplies 1,000 bonus HP, base heal 1,136 and base periodic damage 136 before normal modifiers. The native spell duration, cooldown and cost apply. At level one the same bonus is 20 HP.
- Each Volatile Mana Blaze rank spends 40 percent of maximum mana. The existing rank deals four damage per mana. The higher ranks use 4.4 and 4.8 based on their native 10,000/11,000/12,000 mana ceilings. All three retain the same cooldown with Hastened Manaburn and share the ten-tick immunity with Mana Burn, Blast and Blaze. Match the client spell rows for 11069 and 11070.

## Verification and recovery

Run `python tools/thj_aa_completion_pool.py --check` and `python tools/aa_tbs_policy.py --check`. With `tools` and `tools/tests` on PYTHONPATH, run `python -m unittest test_thj_aa_completion_pool test_aa_tbs_policy test_aa_availability`. The build uses the archived [pre-change policy](policy-before.json), [rank ledger](../thj-all-class-aa-20261019/thj-ranks.json), native catalog fixture, and the additive AA catalog. The release includes a compiled native allowlist, content changes and matching client presentation.

The native controls cover 5,724 Mastery packet cases, 5,808 Mastery purchase cases and the three Combat Fury prerequisite paths across the 696 single, dual and triple class combinations. The [SQL rehearsal](rehearse_pool.py) uses MariaDB 10.11.19 in a disposable container with no network or shared data volume. It imports the captured contents of all four AA tables, two spell preimages and two synthetic ownership records. The [receipt](sql-rehearsal.json) records row-by-row verification, repeated application and rollback on preimage drift. Reproduce it with `python docs/releases/thj-aa-completion/rehearse_pool.py --schema-file PATH/TO/eqemu/utils/sql/peq_aa_tables_post_rework.sql`.

For activation, hold admissions and gameplay writes, verify the current content preimages and the saved ownership guard, then use the supported release procedure. Apply [the rank and effect migration](pool-forward.sql) together with the custom AA content, matching zone build, spell cache, client spell data and AA text. On binary rollback after play, run the [old-zone class and Combat Fury rollback](pool-rollback-after-play.sql). It restores original class masks and skill bonuses while retaining AA definitions, chain links and paid prices so stored ranks and refunds continue to resolve. The earlier policy makes additional ranks dormant.

Player QA should include secondary class purchase, class-release refunds, noneligible controls, relog, protected targets, point and charge expenditure, and the Mage level-49/50 boundary. Compare Headshot/Decapitation/Anatomy results on ordinary and raid targets with the same weapons and gear. Exercise a Warrior/Shadow Knight/Paladin with Tenacity and Mortal Coil plus a Wizard caster trio with Burn ranks, reactivation and target-immunity checks. For a direct-heal character, compare level-29 and level-30 qualifying spells under Abundant Healing. Native fixture measurements cover the bounds above; playtest results and balance acceptance belong in the main release evidence.
