# Discipline acquisition review — December 6, 2026

The 25 scoped review rows resolve to 24 existing current-era acquisition paths
and one later earned-progression route. No confirmed defect in this group
justifies changing a spell, scroll, vendor, class mask or expansion gate.

The accompanying `discipline-dispositions.json` retains one decision per archived
class/spell row, its exact merchant record, spawn record, complete spawn group
and zone admission record. It covers six
Resistant/Fearless memberships, eighteen Berserker nonhub spells and Rage Axe.
These are static acquisition checks, not manual purchase, training or use tests.

## Existing routes

| Scope | Route and evidence |
| --- | --- |
| Resistant Discipline4585 and Fearless Discipline4587 for MNK/ROG/BER | Scribe Florgg50123 and Scribe Gralke50124 in Rathe Mountains sell scrolls66200/66201. Merchant, spawnentry and spawn2 are unconditional at Classic. Item class mask52189 permits all three flagged classes. Rathe Mountains is expansion0 without status/level requirements. |
| Sixteen Berserker nonhub rows, excluding the two cries | Gaddi Buruca202289 in Plane of Knowledge sells the exact existing tomes. Listings and spawns are ungated. PoK has `bypass_expansion_check=1`, no status/level restriction or flag, and the existing ecommons door40620 (`POKTELE500`, min expansion0) targets it. The September20 approved hub specification explicitly retains PoK access. |
| Battle Cry5027 and War Cry5028 | Chaenthe Osere383139 in modern Freeport West sells59914/59915 with unrestricted listings and spawns. Freeport West and Commonlands have explicit expansion bypasses. Existing ungated zone points2348 from Befallen or2340 from Kithicor enter Commonlands408, whose point1577 enters Freeport West383. This route preserves current content; it is not permission to add other GoD spells to Classic vendors. |

Gaddi's sixteen entries are Corroded Axe4937, Blunt Axe4938, Leg Strike4928,
Steel Axe4939, Bearded Axe4940, Head Strike4931, Mithril Axe4941, Divertive
Strike4934, Balanced War Axe4942, Bonesplicer Axe4943, Leg Cut4929, Fleshtear
Axe4944, Cold Steel Cleaving Axe4945, Head Pummel4932, Mithril Bloodaxe4946 and
Distracting Strike4935. Several early tomes also have an ungated Grobb route
through Luruk Dridor52086/merchant40078. The East Commonlands stock Berserker
vendors have expansion7 spawns, so those rows alone would not prove access.

The zone's `expansion` field and its content min/max fields serve different
checks. The inspected EQEmu `zone/zoning.cpp` lines350–366 allows a non-GM player
when the zone expansion is at or below the current expansion **or** its explicit
`bypass_expansion_check` is set. Merely finding an ungated spawn in a later zone
is insufficient. This review checked both conditions. Do not infer acquisition
from the all-expansion client bitmask.

## Rage Axe is earned progression, not an empty definition

Tome59902 teaches Rage Axe4947 at canonical Berserker50. It has two merchant
records: merchant9903 slot407 has no corresponding NPC; Kurlond Axebringer202288
has expansion7 spawn and expansion18 listing. Neither proves Classic access.

Fresh production public-data SELECTs also found nine lootdrop records for59902.
Joining lootdrop_entries through loottable_entries, npc_types, spawnentry and
spawn2 identifies Natimbi and Riwwi named mobs, including Kyv Heartpiercer280075,
Viqu the Blindeye282106 and Dedgerex282107. Thus this is an existing dropped tome
associated with later content, not simply a missing vendor item. There are no
tradeskill_recipe_entries for59902,59914 or59915. The selected tracked quests
have no matching tome references; that negative search is not proof that every
possible quest route has been exhaustively excluded.

The pinned THJ Berserker table lists Rage Axe at50 but supplies no identity-specific
Classic unlock proof. THJ's March21,2025 notes deliberately removed vendor
spells/disciplines otherwise earned through PoP quests; later GoD/OoW cleanup
also argues against converting every low-level row to a vendor. Preserve this
route and its gates until specific earlier-era acquisition evidence exists.

## Evidence and limits

- Base source:87b5549f093c3f2c3ef8114e27f6b862e35bd72e.
- Archived THJ source:c83d409370343adb30eb0e7e57b0e1149af7e6fa,
  `classes-and-abilities/spells-and-abilities/ber.md` and the dated changelog.
- Fresh current-worktree `artifacts/spell-acquisition/local-v3.json` and
  `production-v3.json` include **all** entries in merchant spawn groups, including
  potential nonmerchant competitors. All24 selected current routes passed on
  both captures: exact singleton groups6579/34512/69351, chance100, condition
  filter1, no time gate, spawn condition0/version0, open content/era gates and
  legal class masks/merchant restrictions. No competing entry was found in any
  selected group. The earlier partial-group captures are superseded for this
  determination. Ledger source evidence retains both SHA256 values and times.
- Fresh current-worktree `local-context-v2.json` and `production-context-v2.json`
  verify Classic expansion0, complete zone gates/bypasses and ruleset assignments.
  The captures are dated December7 UTC, still December6 in the owner's
  America/New_York timezone. Kithicor is a verified Classic entry into the stated
  Commonlands/Freeport route; the separately observed Befallen exit is not needed
  to establish that path.
- Additional read-only production SELECTs verified doors, zone_points,
  lootdrop_entries and tradeskill_recipe_entries. Exact replayable statements and
  scoped results are retained in `discipline-route-evidence.json`, rather than
  relying on console output. No character/account data was
  queried, and no gameplay writes were performed. These separate queries were
  not a transactionally locked snapshot.
- Local upstream `E:/EQ_Local_Dev/akk-stack/code/zone/zoning.cpp` was inspected
  for the existing expansion-bypass semantics. It is a source reference, not
  independent proof of the production binary's identity.

Recommended player QA: use an ordinary non-GM held Berserker and visit Gaddi in
PoK and Chaenthe in Freeport West through the stated routes. Purchase/train a
level-appropriate axe, Battle Cry and War Cry; test canonical level and held-class
rejection. Repeat Rathe scribes with Monk/Rogue/Berserker. Verify Rage Axe remains
unavailable from current hub stock, without attempting to weaken its later loot
gates. Existing data needs no deployment or cache refresh for this scoped review.
