# Spell identities and class access review — December 6, 2026

This review resolves or narrows 46 flagged class/spell rows from the earlier
all-class comparison. It establishes **no confirmed current-era acquisition defect
requiring a gameplay change in this subset**. Missing scrolls for triggered,
item-click or AA effects must not be repaired by inventing spell scrolls. The
machine-readable decisions are in [identity-dispositions.json](identity-dispositions.json).

Scope: all 27 identity/class flags except Beastlord Spirit Salve (reviewed with
the priest heal candidates), eight Bind/Jolt rows, six Bard chants and six
unusual nonheal rows. These are documentation memberships, not 46 missing spells.

## Existing routes and alternate identities

| Flag | Current evidence | Decision |
|---|---|---|
| Bind Affinity40971, seven classes | Spell35, scroll15035 is stocked by each corresponding East Commonlands class vendor at canonical levels CLR10, DRU/NEC/WIZ/MAG/ENC12, SHM14. Both IDs are in the archived class pages. | Existing bind acquisition. Preserve spell35; its mana100 differs from40971 mana0. |
| Ranger Jolt40809 | Spell1741, scroll19433, merchant99303 slot64, canonicalRNG50. | Existing Jolt acquisition, **not exact power parity**:1741 costs60 mana and removes500 hate;40809 costs0 and removes5000. Do not silently substitute. |
| Nine SHD-specific pet IDs33634–33642 | Stock491/351/362/492/440/441 give Leering Corpse/Bone Walk/Convoke Shadow/Restless Bones/Animate Dead/Summon Dead at7/14/22/30/38/46. Their scrolls are on Neryth Duskblade, merchant99304, slots7/16/27/37/49/59. Stock442/495/443 are SHD52/58/64. | Current pet progression exists. Later pets remain beyond Classic50. THJ-specific pet statistics are not proven identical; importing their definitions would be separate pet-balance work. |
| Druid Mistwalker759 | Public item references show proc759 on Scimitar of the Mistwalker11604 plus its three scaled tiers. | Item proc, not a missing Druid spell scroll. |
| Warrior Warlord's Fury23528 | AA rank10546 references it; current rank expansion17. Archived table's level912 is not an ordinary spell level. | Preserve AA route and gate, no scroll. This reference alone does not prove the AA is presently trainable. |
| SHD Vicious Bite of Chaos Recourse16420 | Spell16105 names16420 in RecourseLink. | Recourse, no independently acquired scroll. |
| NEC Cascade of Decay I38127 | Cascade of Decay38197 references38127 via SPA383, effect_limit_value1. | Sympathetic trigger, not an independent level51 scroll. |
| SHM Lizard Liver24956 | Lucky Lizard Liver53120 clicks24956. | Item effect, not a missing Shaman scroll. This check establishes the item reference, not its complete earned reward route. |

The alias merchant listings have probability100, no bucket/expansion/content flag
restriction, status0–255, faction_required−100 and classes_required65535. The
corresponding class NPCs997901/997903/997904/997905/997909–997913 have East
Commonlands version0 spawns. These static paths are not a player purchase,
scribing or casting acceptance test. Exact canonical levels come from
`server-mods/code/common/spell_class_catalog.h`, not widened live spell fields.

## Triggered Bard and Enchanter entries

The older report called six level1 Bard chants “placeholders.” The scoped live
query supplies stronger evidence: they are children of real songs through
SPA340 (`SpellTrigger`), carried in `effect_limit_value4`:

| Child | Example parent |
|---|---|
| Chant of Magic22486 | Fufil's Curtailing Chant707 |
| Chant of Flame22487 | Tuyen's Chant of Flame743 |
| Chant of Frost22488 | Tuyen's Chant of Frost744 |
| Chant of Venom22489 | Tuyen's Chant of Poison3566 |
| Chant of Plague22490 | Tuyen's Chant of Disease3567 |
| Chant of Chaos22491 | Ancient: Chaos Chant4971 |

Many later-rank songs also reference these same children. Selo's Drums of the
March81798 and its scaled tiers click22491 as well. Exposing every child as a
level1 song would bypass the parent songs' progression.

Enchanter Ruin Magic31003 is referenced by Purification31082 through SPA340 and
Reklor's Recourse31496 through SPA374 (`ApplyEffect`). Its appearance in an ENC42
table does not establish an independently sold spell. Native semantics are in
`server-mods/code/zone/spell_effects.cpp` (`SpellEffect::SpellTrigger`, around3010),
with SPA constants in the current engine's `common/spdat.h`.

The ordinary capture omits `effect_limit_value1..12`, so its absence of scrolls
cannot distinguish these trigger relationships. The additional scoped query
records those fields without reading any account/character records.

## Genuine differences that remain unproven acquisition additions

* **Paladin hammer memberships675/2181/3135:** archive levels40/50/60 versus
  canonicalPAL255. Existing Cleric scrolls prove the summon exists, not that
  Paladins should gain it in Classic. No class-specific acquisition/gate evidence
  was found. Do not widen server or client ownership from the table alone.
* **Muzzle of Mardu1685:** six extra class memberships at51, versus canonical
  MAG56 and scroll19363. All are outside the current cap. The archived
  [April23,2024 note](https://github.com/P1xt/thj-wiki/blob/c83d409370343adb30eb0e7e57b0e1149af7e6fa/changelog-2024-04.md#L89-L101)
  says it is no longer usable by players, but this may describe equipping the
  summoned pet item rather than casting the summon. **Do not infer spell removal
  or wider ownership from that ambiguous statement.**
* **Fabled Complete Heal39862, People of the Forest36852, Runic Strike36836:**
  absent Nightcap definitions. The
  [March2025 Runic Strike stacking correction](https://github.com/P1xt/thj-wiki/blob/c83d409370343adb30eb0e7e57b0e1149af7e6fa/changelog-2025-03.md#L360)
  corroborates THJ use, but does not establish acquisition, Classic availability
  or a complete implementation. These are potential custom-spell parity work,
  not confirmed broken stock acquisition.
* **Trickster's Visage17783:** Nightcap17783 is `PC Spell - RESERVED`. Preserve
  the reserved identity. An archive numeric-ID match must never overwrite it.
* **Forpar's Aria of Affliction4085, A Little Luck24957, Defoliate699,
  Illusion: Simple Bellikos12322:** definitions exist but there is no captured
  scroll or scoped direct item/AA/recourse/spell-limit reference. Their archived
  class levels do not prove THJ's current-era route. Forpar's local duration/focus
  definition needs separate validation before introducing it; Defoliate is
  plant-target-only. Keep these four explicitly unresolved rather than claim
  confirmed spell absence or invent gates from numeric IDs.

These cases retain the later-era quest/reward restrictions documented in the
earlier [source assessment](../thj-availability-20261206/SOURCES.md). No custom
content, spell definition, strength, class ownership, vendor, client or runtime
was modified by this review.

## Evidence and limitations

The THJ class pages and changelog mirrors are pinned to public archive revision
`c83d409370343adb30eb0e7e57b0e1149af7e6fa`. RetributionEQ2024 entries are predecessor
history, not a current THJ production receipt. Live `thjdi.cc` pages for4085,
36836,12322 and24957 could not be retrieved by the browser tool on this review;
no unsupported details from those unavailable pages are asserted.

Fresh LocalDev public capture: `artifacts/spell-acquisition/local.json`. Scoped
production public SELECT captures:

| Artifact | SHA-256 |
|---|---|
| `artifacts/spell-acquisition/identity-references.json` — item click/proc/worn/focus/scroll, AA spell and RecourseLink references | `2b36e24d762701abdd0ad2838ef324c52df70723a875e17ff49df185479225b8` |
| `artifacts/spell-acquisition/identity-limit-references.json` — spell effect limit references | `19ddb1de60fa7ab42993fe0ee166724efdeeee806b7af9aaaca5abeabe781ff4` |

Queries used the maintained `audit_spell_availability.py` read-only transport.
They cover public gameplay tables only and are independent SELECTs, not a locked
multi-table snapshot. The limited reference query does not exclude arbitrary
quest-generated effects or references stored elsewhere. The results support
specific existing relationships, not proof that every possible route was searched.

Validation for this review:46 unique flagged class/ID dispositions accounted for;
all nine stock SHD pet levels checked against the canonical catalog; eight alias
memberships checked against existing class merchants; explicit production
parent/child relationships retained. No gameplay package or restart is warranted
solely by these findings. Wiki impact is clarification of the audit; no new
player-facing ability or publication is claimed.
