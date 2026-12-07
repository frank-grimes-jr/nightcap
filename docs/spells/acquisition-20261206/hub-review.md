# Broad class-hub acquisition review — December 6, 2026

No confirmed defect was found in the existing Classic class-hub stock. Both fresh
LocalDev and production captures pass **1,747 class/item acquisition paths**,
including all **1,693 THJ class/spell pairs** previously labeled present in the
hub. Every current scroll listing at merchants 99300–99315 is accounted for;
there are zero failed paths and zero unreviewed hub entries. These are public
database/source checks, not player purchase, scribing or casting acceptance.

| Class | Checked class/item paths |
|---|---:|
| Warrior | 4 |
| Cleric | 164 |
| Paladin | 66 |
| Ranger | 64 |
| Shadow Knight | 66 |
| Druid | 236 |
| Monk | 5 |
| Bard | 63 |
| Rogue | 4 |
| Shaman | 165 |
| Necromancer | 176 |
| Wizard | 204 |
| Magician | 181 |
| Enchanter | 275 |
| Beastlord | 71 |
| Berserker | 3 |

## What was checked

`tools/verify_spell_acquisition.py` checks approved stock obligations even if a
listing has disappeared, all current canonical hub listings, and the THJ rows
already stocked there. It uses the original sixteen-class catalog rather than
widened database compatibility columns. Scroll identities, type and class masks;
merchant class/level/status/faction/bucket/probability/era restrictions; merchant
NPC class; and exact unconditional East Commonlands spawn paths are checked.
High-ID custom scrolls are retained. Missing nonhub routes are not inferred from
the number of hub listings, especially for melee disciplines.

The final capture includes **all entries in merchant-associated spawn groups**,
including competing nonmerchant NPCs. Earlier partial captures could not exclude
such competitors. The validator rejects ambiguous groups and requires
`condition_value_filter=1`, matching unconditional `Spawn2::Process`'s default
condition value and `SpawnGroup::GetNPCType`'s filter. Source pointers:
`server-mods/code/zone/spawn2.cpp` and the reviewed local upstream
`akk-stack/code/zone/spawngroup.cpp`. Runtime saved-state, spawn-limit occupancy,
scripted despawn and client behavior are outside this static verification.

The separate context captures verify East Commonlands version 0's ordinary-player
zone gates, ruleset assignment and effective expansion/level rules. Default
ruleset 1 follows `tools/apply-era.ps1`; a zone ruleset override must agree.
The reviewed policy is specifically Classic, level 50. A future era mismatch
fails closed and requires a new approved catalog review.

## Catalog policy and preservation

`docs/pok/catalog-policy.json` and `tools/pok_hub_restock.py` deliberately preserve
the reviewed existing stock pool in `docs/pok/hub-stock-audit.json`, using original
class levels 1–50. The policy is not a promise to sell every spell with a low
level field, nor permission to replace quest/reward acquisition. The checker
verifies those retained original levels against `spell_class_catalog.h` and
reports unexplained current hub entries for review. It never generates SQL.
No vendor, spell definition, class membership, custom item or gameplay value was
changed by this review.

## Reproduction and validation

For each `ENV` of `local` and `production`:

```text
python tools/verify_spell_acquisition.py --capture artifacts/spell-acquisition/ENV-v3.json --context artifacts/spell-acquisition/ENV-context-v2.json --matrix docs/spells/thj-availability-20261206/ENV/class-spells.csv --output artifacts/spell-acquisition/ENV-hub-review-v3.json
python -m unittest tools.tests.test_spell_acquisition -v
```

Both final reports contain capture/context/catalog/policy/era/matrix hashes and
the complete individual results; raw reports remain in local artifacts. Eleven
regression tests pass, covering restricted or probabilistic listings, later eras,
conditional/time/random/competing spawns, mismatched condition filters, locked
zones and ruleset overrides, ineligible scrolls, missing approved stock,
malformed/incomplete inputs and high-ID scroll preservation. A review result
returns a nonzero CLI status. Separate SELECT reads are not a locked snapshot.

Player QA remains: use ordinary held-class characters at the East Commonlands
vendors, purchase and scribe representative low/middle/level-50 spells and tomes,
verify canonical level enforcement and multiclass access, and retain later-era
restrictions. No gameplay deployment or restart is required for this read-only
hub result; nonhub/identity findings are documented separately.
