# Kunark armor continuity · December 15, 2026

**Combat correction.** Use the [saved-grip retest](followup.md) for Fiery
Avenger and Executioner's Blade comparisons. The earlier combat fixture
could equip a shield alongside default two-handed stats. The armor
definitions and socket tests are unaffected.

**Installed on Nightcap Kunark QA only.** The shared worlds remain at expansion 0
with both level caps 50. The private realm uses expansion 1 and both caps 60.
The private supervisor rebuilt the cache and passed its health check. The private
launcher and relay passed. Virella entered the saved Peak zone and camped.
No player acceptance, shared release, wiki publication or client patch is claimed.

## Equipment

[Manifest](continuity-items.csv) covers 76 reviewed stock families at four
qualities. Only empty visible third sockets on six major armor slots become type
22. The other sockets and installed augments stay in place. Preexisting chest
sockets are untouched. Classic direct-drop overlap was excluded. No additional
loot rolls, free augments, custom item edits or character updates.

[Native measurements](continuity-effects.csv) cover all 44 new effect definitions.
Other fields, including existing clicks, remain unchanged. Each focus measurement
uses 40 evaluations of an eligible spell. The percentage is the resolver output
before downstream caps, costs, resists or criticals. It is not final throughput.

| Effect | Eligible items | Measured output |
|---|---|---|
| Mana Preservation IV | Deepwater Helm, Donal’s Helm of Mourning, Froglok Bonecaster’s Robe | 10% |
| Spell Haste IV | Jaundiced Bone Helm, Elder Spiritist’s Helm, Tanned Iksar Hide Leggings | 15% |
| Improved Damage IV | Ghostly Robes | 200% in the existing THJ resolver |
| Regeneration II | Crescent Gi, Incarnadine Breastplate | 2 HP per tick |
| Vengeance I | Coif of Wrath, Wrapped Leggings of the Berserker | 20 ATK |

Ghostly Robes were retested with Wizard as the primary class. Ice Comet,
Sunstrike, Draught of Fire and Draught of Ice qualified. Greater Healing returned
zero damage focus. A first test using a character without Ice Comet returned
zero. No spell definitions or focus formulas changed.

## Testing

Run python -B docs/qa/kunark/check_continuity.py for the offline checks.
The isolated native harness and its dated inputs, build scripts and results live
under artifacts/realm/balance/round7 in the kunark-catalog-20261212 checkout.
Native socket insertion and readback passed on every definition with Rimeheart
Diamond. The harness enforces lore, race, class, slot, level and augment
restrictions. Donal’s Vambraces have item type 11, so native armor-only scales
were rejected. The accepted arm fixture uses a Decayed Froglok Eye. This
preexisting classification was left unchanged.

[Set measurements](continuity-sets.csv) cover 16 level 60 primary classes and
five equipment variants, without AA or spell buffs. Each has 20 equipped items.
Warrior and Cleric coverage is supplied by held classes, with Monk when needed.
These are multiclass ceilings, not single-class suits. Empty is the unaugmented
baseline. Scales fills the six major slots and two wrists with type 7 augments.
Heals, damage and melee use eight type 7 and six type 22 augments. They test
repeated non-LORE gear, including Rimeheart Diamond, Abyssal Thoughtpearl and
Emberheart Garnet. Cosmetic sockets are excluded. This is a stacking test,
not an assertion that every character can easily earn the pieces.

[385 combat trials](continuity-combat.csv) used five paired seeds per arm per
opponent, one native opponent, trained skills, explicit loadouts and a 900 second
limit. The harness used a synthetic clock. Adds and manual execution remain open.
The initial 240 runs used the original cache. The last 105 armor and 40 Wizard
runs used the candidate. Palwar projections used 3,402 replayed AA points with
604 expended points excluded. The other builds used 200. No Venril pulls.

- Mage and Beastlord variants 0, 1 and 2 measure no pet, pet and pet with Greater
  Healing attempted below 55% when the owner is above 70% with over 1,500 mana.
  These are accepted cast starts. Pet presence rose from 71.5% to 89.4% of
  time for Mage and 49.9% to 88.0% for Beastlord. Combined victories fell
  from four to three out of twenty. Protecting the pet costs the owner actions.
- Rogue and Berserker variants compare the special disabled, enabled, and a
  weapon swap. The two piercing weapons produced no Backstab damage in these
  frontal dragon fights. Frenzy produced 142,066 damage in ten attempts with
  the initial weapon and 126,772 with Executioner’s Blade. The latter improved
  overall progress. Ranger variants compare a 75-unit pull without shots,
  the same pull with shots and starting at melee range. The opener produced
  324 bow damage. This does not measure sustained kiting.
- The six main-hand and armor comparisons used Xygoz, Phara Dar and Nexona.
  Scimitar won 8/15 versus Fiery Avenger 7/15. With compatible augments
  restored, Crown of Rile won 9/15 and Grey Suede Boots 6/15. The retained
  main-hand control won 7/15. No single reward is proven mandatory.
- The four Deepwater variants all retained healing scales. Emptyset leaves
  the six type 22 slots unfilled. All four won 10/15. None defeated Xygoz.
  Medians include deaths. The Wizard controls compare two different robes
  and main hands. Plain won 6/10, robe 2/10, staff 1/10 and both 0/10.
  Different item stats and rotations prevent isolating the damage focus by wins.

## Positional controls

[35 additional one-minute samples](continuity-practice.csv) used a stationary
non-raid frenzied pox scarab fixture. AI and basic attacks were off, target
health was replenished between pulses, and the probe requested one skill with
native cooldowns and hit checks. These are not kills. The original scarab room
blocked the 75-unit line of sight, so the ranged test used open space in the
same zone. No spawn, class ability, rule or NPC definition was edited.

Across five seeds per variant the Sarnak War Bow dealt 7,853 damage. Rogue
controls with Sebilite Croaking Dirk and Fester recorded zero frontal Backstab
damage, then 28,010 and 32,764 respectively when behind. The test allocation
does not establish behavior with frontal AA investment. See TryBackstab and
its frontal chance and minimum-damage paths in zone/special_attacks.cpp.
Frenzy totaled 12,760 and 12,219 with the two weapon setups. These controls
support testing AA allocation and time in range before changing formulas.

The wiki refresh check on the active checkout with working changes still
reports earlier source drift. No private test data was published or ledger advanced.

## Operations and rollback

The checkout contains continuity.py, a transaction renderer pinned to the
manifest. Use only with the private supervisor offline, no players and a fresh
private backup. Supply the verified private database hostname. Default output
rehearses and rolls back. Use --commit only after rehearsal. Before player use,
--reverse renders the inverse. Never reverse occupied sockets. Check all storage,
including corpses and shared banks, before any later rollback. Inventory and
world checks in the renderer do not replace that review. Rebuild through the
private supervisor and verify shared/items, the unchanged zone, launcher and login.
The forward and reverse rehearsals passed. All non-target rows matched before
and after. The scoped backup and readback are in round7/qa-items-before.sql
and round7/qa-deployed.json. Do not distribute the private backup.

- Tested and installed items SHA-256 3f70dfaf9af1011193279a2cbdf392e26a65b70e8934c031b7c4e1b6ba86ef67
- Previous items SHA-256 dd6bb8c77e0cee832f0084b0557a45f8df8b6f8f797a36ad46c124d98dedb738
- Zone SHA-256 989fc70866f5649b562eaaf292b58bf97f2a8df13421d7eafb579143114f94a0

## Player checks

On the private realm, inspect the Deepwater Helm from the Old Sebilis crypt
caretaker. Confirm the third socket and Mana Preservation IV. Fit a compatible
type 22 garnet, zone and relog. Verify the original click remains. Compare
a matching spell and equipment control, then test Crown of Rile in the Peak.
Check duplicate focus behavior and occupied sockets during quality upgrades.
These checks remain open. The private catalog has no public wiki impact.
