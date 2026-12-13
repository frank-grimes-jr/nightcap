# Kunark class catalog · December 12, 2026

Test candidate only. Keep era.json set to Classic, ruleset 1 expansion 0 and both
level caps at 50. The release validator still rejects Kunark. No SQL installation,
client update, AA changes, book mutations, quest edits or cache rebuild. The
production and LocalDev game processes have not been replaced by this change.

## Scope

[Class decisions](../../../config/kunark-classes.csv) cover all 727 original
class assignments from 51 through 60. The explicit allowlist includes 335 core
and 26 continuity assignments (326 IDs, 270 beyond the Classic set). Hold 332 and
defer 34 shared assignments. The original minimum across held classes continues
to qualify a Classic spell through 50. Higher-level permissions require the
specific class at its own level and the effective personal ceiling. Early books,
item clicks, procs, AA effects, custom spells and GM behavior retain their paths.
No membership grants an automatic spell, tome or pet.

Use the [archived THJ comparison](../thj-availability-20261206/SOURCES.md),
[EQ Spell Tracker](https://ysutoolbox.com/tools/spell-tracker) and
[FV discipline list](https://fvproject.com/index.php/Disciplines) as evidence.
The original class catalog and current Nightcap item IDs control. Keep Heroic
Bond 1538 via scroll 19224 and hold duplicate 1536. Defer Zephyr 24771 and
mercenary 17188. Leave the ambiguous lower-level Defoliate and Kragg's Salve
definitions alone. Never unlock from a name match or level range.

The 361 assignments use 189 era merchant routes, 125 drops, 21 merchants in
existing bypass zones, 15 exchange routes and 11 new named drops. These are
preferred routes, not exclusive sources. Preserve rare drops including Torpor,
Sunstrike and Call of the Hero. No blanket hub restock.

## Additional loot in a future unlocked environment

One independent roll per fresh matching public stock spawn only. Percentages
are per item, mutually exclusive. A miss leaves all ordinary loot intact. Keep
the original later-era routes. The additional level 50 Rage Axe is a catch-up
drop in Kunark. Its Classic permissions do not change.

| Zone and NPC | First reward | Second reward | Each |
|---|---|---|---:|
| City of Mist black reavers (six spawn points) | Rage Axe | Spirit of Omakin | 10% |
| Burning Wood, Nezekezena | Spirit of Snow | Ice Shard | 15% |
| Chardok, Captain Di'ouz | Bloodseeker's Axe | Spirit of Zehkes | 15% |
| Karnor's Castle, Venril Sathir | Spirit of Khurenz | Spirit of Flame | 20% |
| Sebilis, Tolapumj | Spirit of Khurenz | Spirit of Flame | 15% |
| Chardok, Prince Selrach | Spirit of Khati Sha | Battlerage Axe | 15% |
| Chardok, Queen Velazul | Savagery | Sha's Advantage | 20% |
| Sebilis, Trakanon | Spirit of Khati Sha | Battlerage Axe | 20% |

## Reproduce and release boundary

Run python tools/personal_era_policy.py --check --era 0 --max-level 50.
An explicit --era 1 --max-level 60 must fail. After any reviewed roster change,
update REVIEWED in tools/kunark_classes.py and regenerate via the policy tool.
Run python -m unittest discover -s tools/tests -p test_kunark_classes.py and
repeat with test_personal*.py on the Windows native test host.

Review evidence covers native fixture tests of the real gate at every listed
level, one below it, all slots, loss of membership, missing credential, global
lock, original Classic levels, both Cairnwright IDs, warder ownership and 100
roll values for each spawn. The two changed translation units compiled with
Clang C++20 in isolation. LocalDev and production read-only checks matched 344
item definitions (343 catalog items plus Rage Axe), all 13 exact spawn IDs,
loot tables and both level caps. This does not certify a linked server, merchant
visibility, script execution, loot balance or live player experience.

A future deployment must build nightcap_progression.cpp and spawn2.cpp with
both new common headers against the then-active paired release. Keep matching
world rules, existing socket/cache assets and newer combat patches. Do not replay
the original personal-era installer. Roll back with the previous paired binary
while globally locked. No player data restoration. After a future opening,
preserve all earned items and books. AA curation and release readiness are
independent prerequisites.

## In-game QA for test

On ordinary Classic, hail Ancient Chronicler in East Commonlands at 50. Verify
quest 9840, relog and confirm both qualified and unqualified characters remain
capped at 50 with no new access. Check existing lower-level heals and disciplines.
Do not raise a shared server's expansion for this QA.

Only in a separate future unlocked rehearsal, test each example below one level
early and at the stated level with and without the credential. Test each class
in all slots, then remove it, relog and retry. Check timers, mana, targets, cast
results and retained books. Test a Warrior/Paladin with Resistant Discipline,
then remove Warrior and confirm Paladin alone cannot activate it.

| Class | Allowed assignments | Check |
|---|---:|---|
| Warrior | 9 | Rathe Mountains, Scribe Gralke, Defensive 55 |
| Cleric | 32 | Firiona Vie, Clarissa Heartweaver, Remedy 51 and Frist Furtun exchange for Heroic Bond 52 |
| Paladin | 16 | Superior Healing 57 and Resurrection 59 |
| Ranger | 8 | Greater Healing 57, preserve existing lower-level heal strength |
| Shadow Knight | 18 | Drain Soul 60 on a living target |
| Druid | 33 | Samitha Lightheart exchange in Firiona Vie, Egress 52 |
| Monk | 8 | PoK, Beorobin Amondson, Stonestance 51 through Ashenhand 60 |
| Bard | 19 | Firiona Vie, Balik Wolftrot, Kazumi's Note of Preservation 60 |
| Rogue | 6 | Rathe Mountains, Scribe Florgg, Duelist 59 |
| Shaman | 37 | Torpor 60 from Sebilis, check healing and slow |
| Necromancer | 29 | Emissary of Thule 59, check reagent and pet ownership |
| Wizard | 38 | Sunstrike 60 from Sebilis |
| Magician | 32 | Call of the Hero 55, group target and reagent |
| Enchanter | 28 | Gracie F-Liler in Firiona Vie, Clarity II exchange at 52 |
| Beastlord | 36 | Warders at 54, 56, 58 and 60 from the table above |
| Berserker | 12 | Bloodseeker's Axe 55 and Battlerage Axe 60, items 69021 and 69022 |

Verify every bonus source, restoration without reroll and zero bonus in private
instances. Check original NPC drops and all ordinary merchant stock survive.
No in-game acceptance yet. Wiki impact reviewed on the candidate and main guide.
The disabled catalog adds no live instructions, item changes, commands or public
release. Retain the existing wiki review backlog and update guides at activation.
