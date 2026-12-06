# THJ spell availability evidence

Reviewed December 6, 2026. This is an availability audit, not authorization to
import every archived spell, change healing strength, or unlock another expansion.

## Archived THJ sources

The public [P1xt/thj-wiki archive](https://github.com/P1xt/thj-wiki/tree/c83d409370343adb30eb0e7e57b0e1149af7e6fa)
is pinned to `c83d409370343adb30eb0e7e57b0e1149af7e6fa`. The local research copy is
`artifacts/thj-wiki`. Its sixteen class pages contain 2,956 linked spell/discipline
rows. These pages document identities and levels; they do not prove complete
catalogs, acquisition routes, or current-era availability. The Warrior page has
only three rows, and other pages contain custom, later-era and duplicate identities.

| Evidence | What it establishes | Limit |
|---|---|---|
| [June 27, 2024 changelog](https://github.com/P1xt/thj-wiki/blob/c83d409370343adb30eb0e7e57b0e1149af7e6fa/changelog-2024-06.md#L21-L33), Retribution EQ | Announces Spirit Salve for SHM/BST at Bazaar; also adds Ranger Falcon Eye. | Predecessor announcement marked pending reboot; no explicit Classic gate or deployment receipt. |
| [July 3, 2024 changelog](https://github.com/P1xt/thj-wiki/blob/c83d409370343adb30eb0e7e57b0e1149af7e6fa/changelog-2024-07.md#L696-L702) | Removes Spirit Salve's line-of-sight requirement. | Corroborates the spell's intended use, not an expansion unlock. |
| [Shaman table](https://github.com/P1xt/thj-wiki/blob/c83d409370343adb30eb0e7e57b0e1149af7e6fa/classes-and-abilities/spells-and-abilities/shm.md#L190), [Beastlord table](https://github.com/P1xt/thj-wiki/blob/c83d409370343adb30eb0e7e57b0e1149af7e6fa/classes-and-abilities/spells-and-abilities/bst.md#L136) | Documents Spirit Salve 6874 at SHM39/BST48. | Class tables do not supply per-spell merchant or expansion proof. |
| [March 21, 2025 changelog](https://github.com/P1xt/thj-wiki/blob/c83d409370343adb30eb0e7e57b0e1149af7e6fa/changelog-2025-03.md#L71-L80), Catapultam | Removes vendor spells/disciplines obtainable from PoP quests. | A spell absent from a vendor can be intentionally quest-earned. |
| [April 2, 2025 changelog](https://github.com/P1xt/thj-wiki/blob/c83d409370343adb30eb0e7e57b0e1149af7e6fa/changelog-2025-04.md#L332-L381), Catapultam | Routes LDoN 61–65 spells through PoP parchment rewards and 50–60 spells through Velious bosses; removes mistakenly remaining GoD/OoW spells from vendors and player books. | Does not enumerate the removed spells. An old availability announcement cannot override this later policy without identity-specific evidence. |
| [Bazaar vendor guide](https://github.com/P1xt/thj-wiki/blob/c83d409370343adb30eb0e7e57b0e1149af7e6fa/getting-started/THJ-Tips.md#L78-L82) | Describes level-50-and-below stock with exceptions. | Not a promise that every level-50 spell is stocked or Classic-eligible. |

The Cleric, Druid, Shaman and Beastlord tables carry April 26, 2025 dates and still
list the six healing identities below after the April 2 cleanup. That is useful
corroboration, but a wiki table can be stale; it is not positive proof of their
Classic-era THJ unlocks. There are no spell-specific acquisition anchors for
these six beyond the Spirit Salve changelog entries.

## Six acquisition candidates, not six fast-heal fixes

The current LocalDev and production captures are summarized in
[local/class-spells.csv](local/class-spells.csv) and
[production/class-spells.csv](production/class-spells.csv). All six spell
definitions exist, but the audit found no scroll items for them. Spirit Salve's
Beastlord entry additionally differs: archived THJ level48 versus Nightcap's
canonical255 (unavailable). Widened compatibility class fields are not authority
to grant it.

| Spell | Archived THJ class/level | Current base cast time |
|---|---|---:|
| Nature's Renewal 6873 | DRU39 | 3.5 seconds |
| Spirit Salve 6874 | SHM39, BST48 | 3.5 seconds |
| Healing Light 6875 | CLR39 | 3.5 seconds |
| Forest's Renewal 6876 | DRU49 | 3.75 seconds |
| Kragg's Salve 6877 | SHM49 | 3.75 seconds |
| Greater Healing Light 6878 | CLR49 | 3.75 seconds |

None meets this audit's fast-heal cutoff of a base cast time at or below
2.5 seconds. Missing acquisition is distinct from missing spell definitions,
cast-speed tuning, or ineffective healing. This evidence does not justify
speculative scroll/vendor additions or shortening these casts. Greater Healing
and custom content remain outside this availability correction.

## Retail retrofit context and retrieval limits

The developer-authored July 13, 2016 EverQuest patch, preserved in a
[patch transcription](https://library.bastiongame.com/patches/2016-07-13-1),
introduced five low-level healing choices across server rulesets: Healing Light
(CLR45), Nature's Renewal (DRU39), Forest's Renewal (DRU49), Spirit Salve (SHM40)
and Kragg's Salve (SHM50). Their scrolls were placed on class vendors already
selling Superior Healing. This supports treating them as progression retrofits,
rather than inferring an OoW unlock from their numeric IDs. It does not prove
THJ's Classic rules or justify importing retail levels that differ from THJ.
Greater Healing Light 6878 is not named in that retrofit.

The [contemporaneous patch discussion](https://www.redguides.com/community/threads/server-downtime-weds-july-13-6-30-am-pdt.43770/)
links the [original developer test-update thread](https://forums.daybreakgames.com/eq/index.php?threads/test-update-07-11-16-patch-notes-and-discussions.234019/#post-3452115).
The official forum could not be retrieved during this audit; its replacement
hostname also failed DNS resolution. The surviving transcriptions agree, but are
not a newly verified official-host response. The later August 17, 2016 patch
[transcription](https://edsogolow.com/2016/08/29/614/patch-notes/) also describes
Beastlord access to Spirit Salve at48 and removal of group/line-of-sight limits
from the priest retrofit heals. Its official primary page was not retrieved.

Therefore **none of the six has direct, identity-specific Classic-era THJ unlock
proof in the retrieved material**. Record them for acquisition/era review; do not
silently add all six to the current merchants or assign an expansion from an ID.

## Separate behavior follow-ups

The [March 21, 2025 THJ spell update](https://github.com/P1xt/thj-wiki/blob/c83d409370343adb30eb0e7e57b0e1149af7e6fa/changelog-2025-03.md#L118-L151)
explicitly exempts cast direct heals from ordinary melee-damage interruption,
while retaining movement, stun and silence interruption. This is a confirmed
documented THJ behavior difference worth measuring independently. It is not a
missing-spell acquisition fix and is not implemented by this availability pass.

The [May 22, 2025 update](https://github.com/P1xt/thj-wiki/blob/c83d409370343adb30eb0e7e57b0e1149af7e6fa/changelog-2025-05.md#L103-L118)
changes Shaman HoT timing and Tnarg's Mending. The latter is level62 in the archive,
and the note omits its exact new mana/heal values. Preserve it as later-expansion
research, not a reason to invent current-era values. Pet heals, lifetaps, Bard
regeneration songs and healing disciplines require their own delivery/target
checks and must not be treated as ordinary direct heals solely by name.
