# Narrow equipment rounding correction — December 6, 2026

Installed and independently verified on LocalDev on December 6. Source is merged
through dev and test (PRs 553 and 554). Main PR 552 remains draft; this correction
is not on main or production. Owner in-game QA below remains open.

The full content/cache rehearsal, guarded forward/replay/inverse checks and
post-open verification passed: 207,225 corrected definitions and 117,573
unchanged definitions. Saved player state, AA catalogs and market checks passed.
Both native candidates passed 569 positive and 60,407 protected-field mutation
checks. The separate stats audit found no approved bonus losses on eligible
augments/upgrades. See [LocalDev verification](local-verified.json),
[preparation](local-preparation.json), [native evidence](native/README.md),
[stats audit](stats-preservation-audit.json) and [SQL tests](correction-sql-validation.json).

Relog to refresh existing copies; this correction requires no client download.
The installed binary preserves its named LocalDev baseline; it does not certify
every concurrent change on test. Before production promotion, capture the actual
current production successor and repeat its paired native/content rehearsal.

The owner clarified that friendly numbers apply only to HP, mana, Healing Amount
and Spell Damage on augments and scaled equipment. The December 5 blanket pass
also rounded AC, ordinary attributes and heroics; that expansion was unintended.

The corrected target begins with the authenticated pre-December-5 definitions.
Restore all twenty excluded fields exactly, retaining legitimate earlier tier
multipliers and Classic balance changes. Retain upward multiples of five only
for the four approved fields on actual augments or verified upgraded equipment.
Normal, unscaled equipment retains all of its original values. A previously
intentional Classic bonus that was already rounded before December 5 stays.
Never estimate original values by subtracting from a rounded number.

## Exact scope

- Augments require the real item class and augment type, not a name convention.
- Stock upgrades require an existing Normal base, the authored offset, and the
  exact matching quality name. Quest-only epic upgrades additionally require the
  explicit authored epic allowlist.
- Dungeon upgrades use their compiler's quality metadata. Renamed Chapterhouse
  and Warhelm copies of Polished rewards use explicit compiler identities.
- Hunt upgrades use all 168 exact compiler identities from the approved catalog;
  their 56 Normal counterparts remain outside rounding.
- Last Lantern grades Oathbound, Restored and Complete are upgraded equipment;
  its Normal grade is not. All non-stat campaign content stays unchanged.

Damage, delay, effects, sockets, percentages, acquisition and item identities are
outside this correction. Existing equipment and inventory refer to the updated
definitions; no item replacement, inventory rewrite or player snapshot restore
is permitted. Combat and healing formulas, including Greater Healing, stay.
Removing accidental attribute/heroic increases can reduce derived totals; this
is restoration of the intended stats, not a new formula adjustment.

## Implementation and required validation

`tools/item_bonus_scope.py` owns target identity. `item_bonus_rounding.py` owns
the four-field policy and exact original/current/corrected vectors.
`item_bonus_bootstrap.py` replaces only the final broad fresh-install pass.
The original December 5 policy and its immutable release packages remain intact
as evidence. They must not be replayed against the new release.

Regenerated Dungeon and Last Lantern guards start from authored definitions,
not observed mutable live rows. All 441 Dungeon and 128 Lantern definitions and
all protected non-stat checks must remain covered. A matching zone build and
item cache are required. Current production is the Twin Grip successor; the
correction must preserve its native changes, AA catalog and signed client.

Fresh full-row hashes must prove that each correction target still matches its
reviewed December 5 afterimage. Later item edits require review, not overwriting.
Use full-row guarded forward/inverse SQL, an isolated content/cache rehearsal,
and separate LocalDev/production runtime validation. Preserve earned AA state,
training, augment custody and the complete current inventory.

## Player checks on test

1. Relog Palwar and inspect existing worn, bagged and augmented items without
   obtaining replacements. STR 7, STA 13 or heroic WIS 1 must be retained when
   those are the recorded pre-rounding values.
2. Check an augment with original HP 111 and Spell Damage 11: retained rounded
   values are 115 and 15. Check a comparable Normal unscaled item: its original
   HP 111 stays 111. These are examples, not invented live item measurements.
3. Compare Normal, Polished, Exalted and Ascended stock family members. Legitimate
   tier improvements remain, but ordinary attributes need not end in five or zero.
4. Verify the same effects, weapon damage/delay, sockets, charges and training
   before and after moving equipment, camping and reconnecting.
5. Verify Greater Healing and fast heals with the same buffs and AAs. Separate
   changes in gear-derived stats from unchanged spell formulas. Exercise ordinary
   combat and Nagafen in soldungb / Cazic-Thule in fearplane for sustain and defense.

Manual acceptance and any static wiki publication remain separate gates.
