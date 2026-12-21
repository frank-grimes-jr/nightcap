# Ascended cultural armor • December 21, 2026

The requested scope is the finished cultural armor candidate from 0a2c18b00.
The owner authorized testing, main integration and production deployment for this
change. No standing exception to owner in-game acceptance. See [status](../../status.md)
for the deployment result.

Main f8b3eb49a went live on OVH at 00:42 UTC. The verified 70,765,939-byte
PEQ backup, matching inverse and operator remain under the private release
`cultural-armor-20261221-v1`. Logins closed briefly with zero players.
All 15 native workers were preserved, including 12 zones.
See the [production receipt](production.json) and [wiki impact](wiki-review.json).
The [public guide](../../ops/wiki-loot-filters.md) shipped with the Loot Finder.
Player acceptance and LocalDev deployment remain separate.

## Selection and safety

[Catalog](../../items/cultural-armor-catalog.json) and [decision](../../adr/0090-ascended-cultural-armor.md).
The 800 Smithing and 241 Tailoring recipes award 944 distinct existing Ascended items.
Some pieces have multiple recipes. No new unlocks. Exclude general
armor, materials, tools, weapons, shields, jewelry and other quest rewards. Keep
already-crafted items, the 866 returned tool rows, failure and salvage outputs,
skill checks and alternate uses of the same kits. No balance or damage retune.
Mithaniel Marr recipe 27826, entry 277732, changes 23414 to 623414.
Its AC changes from 9 to 18, STR from 4 to 8 and WIS from 2 to 4 on the
new reward. The new piece also has 2 heroic STR. The deity mask remains 256.

All 1,041 recipes and 8,820 entries matched October's full capture. 1,002 item
definitions have since changed through existing stat and effect updates.
[Plan](plan.json) pins current production rows and the inverse. All 1,888 definitions
passed identity and active cache checks. No component use or task dependency in
2,675 activities. Scanned 8,183 production scripts. Five additional literal
matches were currency, veteran AA, a date and a coordinate. No direct dependency
found. Computed script references remain a limitation.

## Test and activate

From a clean checkout use a new private folder for each capture and plan.
Keep raw data, both SQL files and all backups outside version control.

```powershell
python -B -m unittest tools.tests.test_cultural_armor
python -B tools/tests/test_tradeskill_stacks.py
python -B tools/tests/test_tradeskill_auto.py
python -B -X utf8 tools/capture_cultural_armor.py --output PRIVATE/before.json
python -B -X utf8 tools/cultural_armor_migration.py PRIVATE/before.json --output PRIVATE/plan
python -B -X utf8 tools/rehearse_cultural_armor.py PRIVATE/before.json --report PRIVATE/rehearsal.json
```

Passed 20 planner tests and 18 Experiment and 7 automatic combine tests against
the current native controllers. Controller tests mock output and client boundaries.
[14 MariaDB checks](rehearsal.json) used a network-isolated MariaDB 10.11.19
fixture with a temporary volume. Compared all reward and failure rows before,
after and after inverse. Replay and drift tests must fail without changes.
No player character was used for these tests.

The release operator and data are retained privately under
`E:/EQ_Local_Dev/artifacts/cultural-armor-1221`. Check current game image, cache,
workers, actual online count, locks and previous recipe values. Verify a full
single-transaction PEQ backup before the first write. With zero players,
briefly close gateway admission, check again and apply the guarded forward SQL
without force. Reject content, schema, trigger or membership drift. Compare the
entire entry table to an independent projection, all recipe metadata, inventory,
character skills, learned recipes, worker identities and both cache hashes.
Reopen admission and verify again. No world or zone restart. No client download.
ZoneDatabase::GetTradeRecipe queries success rows per attempt in
`server-mods/code/zone/tradeskills.cpp`. Both paths call Client::TradeskillExecute.

For rollback, repeat backup and quiet-window checks, verify exact postimage,
apply the matching guarded rollback.sql and compare to the full original entry
digest. A failed procedure can leave its definition behind. Inspect it before
removing only the confirmed release procedure. Preserve all earned items,
consumed ingredients, receipts and player activity. Never restore inventories.

## In-game QA for test and live

1. Buy a Plate Belt Mold and Smithy Hammer from Berrin and Leather Padding
   from Haldra in East Commonlands. At West Freeport /loc -355, 42, -10
   or South Qeynos /loc 374, -369, 0 combine them with two High Quality
   Folded Sheet Metal, one Chain Jointing, one Sea Temper and one Imbued Diamond.
   On success expect one Imbued Field Plate Girdle (Ascended), Mithaniel Marr,
   623414, plus the hammer. Check Smithing trivial 222, the exact costs,
   deity and slot, equip on an eligible class and reconnect. Retain a Normal
   control. Verify it stays Normal.
2. Repeat a learned recipe via Craft All. Each success gives one piece.
   Check empty and full cursor handling. On failure verify no armor, the hammer
   returned once, normal salvage, skill gains and stack leftovers.
3. Use the Kaladim forge for recipe 4168 or 4169 and verify Dwarven Plate Boots
   604427 and the hammer. Use the Erudite sewing kit for recipe 2737 and
   verify Imbued Steelsilk Breastplate 625681.
4. Compare a cultural weapon, a general tailoring combine and a material recipe.
   Each keeps its previous result. Check any affected quest hand-in. Player
   acceptance and graphical inventory checks remain open.

## Wiki impact

The verified Dragonstones source is the baseline. Run wiki_update.py with the
retained Dragonstones release directory and a fresh paired/wiki path. The
optional --mirror also applies the shared paragraphs to the older Git mirror.
Review Home, Features, Changes, Equipment, Tradeskills, Change Log, the page
directory and search together. No changes to commands, catalogs, generated
item/zone values, other guides or loot rates. The eight changed files preserve
the 950-file inventory. The 24 Python guide, language and refresh tests,
seven comparison tests, search and seven equipment checks passed. Compare full
existing reward and zone articles when both versions include Type 7 sections.
The original staging receipt predates the [verified publication](../../ops/wiki-loot-filters.json).
