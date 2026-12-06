# Narrow equipment rounding correction — December 6, 2026

Installed and independently verified on both LocalDev and production on
December 6. Main PR 552 is merged. Production corrected 207,225 definitions and
preserved 117,574 others; all twelve workers passed post-open verification.
The new build preserves the later Twin Grip Dual Wield/animation release.

Full content/cache rehearsal, guarded forward/replay/inverse tests, stopped backup,
saved-state, AA catalog, market and independent runtime checks passed. The audit
found no approved bonus losses on eligible augments/upgrades. See
[production verification](production-verified.json), [LocalDev verification](local-verified.json),
[native successor](native/successor-native-audit.json) and [stats audit](stats-preservation-audit.json).

Relog to refresh existing copies; this correction requires no client download.
Owner authorization allowed promotion; manual gameplay acceptance remains open.
The source wiki is updated separately from the unpublished public website.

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
