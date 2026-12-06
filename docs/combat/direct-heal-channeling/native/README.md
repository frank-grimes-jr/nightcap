# Native build and measurement evidence

`build.py` authenticates all 144 retained link inputs and their recorded source inputs, then freshly relinks each current deployed baseline exactly. This is a reproducible incremental successor, not a claim of a full-source rebuild. The LocalDev and production histories differ, so the reviewed patch is applied separately to each retained `attack.cpp`. Only that consumer object changes; the other 143 inputs remain byte-identical, including the latest item-stat correction and production Twin Grip work.

The builder uses new directories under `/tmp/nightcap-direct-heal-channeling-20261206-v2` in `nightcap-qa-build-20261127`. The earlier v1 attempt stopped before compilation; its baseline evidence remains retained. Baseline recipes from the December 6 item-stat correction describe the dungeon-service compile environment. Attack compilation additionally requires its authenticated retained header overlays. Production's old PCH cannot represent the later Twin Grip declarations, so the production consumer uses the original compiler options and a copied ordinary preamble with those retained headers instead. This does not rebuild or replace any other shipping object.

Each successor is checked with `ldd -r`, a missing-config startup that fails before any database connection, and the retained ELF verifier proving debug stripping preserves loadable/allocated content. Full receipts and shipping binaries are under `artifacts/direct-heal-channeling/native/v2/{local,production}/`; the compact build receipts in this directory are suitable for source control.

`measure.py` builds separate diagnostic executables from each current link set, replacing `main` with a restricted public-QA entry point and adding `probe.cpp`. Baseline and candidate differ by the same attack object as the shipping package. It disables world/QueryServ connection and automatic DB updates, checks the fixture database identity before startup, and never installs binaries or changes live services. Current target-specific spell and item caches are copied to owned isolated fixture files because the native shared-memory loader opens them read/write. Their hashes must remain unchanged after the run. Fixture configuration is not copied into evidence.

The probe equips no items and forces maximum HP/mana and Healing Amount controls. It performs 25 class/spell pairs across Cleric, Paladin, Ranger, Druid, Shaman and Beastlord: Minor Healing, Light Healing and Healing for each; Salve for Paladin/Ranger/Beastlord; Greater Healing for Cleric/Paladin/Druid/Shaman. Each binary runs 25,000 timed-cast completion checks: 100 attempts per pair, five pressure/movement modes, with the sympathetic buff absent/present. Hits go through actual `CommonDamage`, not assigned hit counters. Separate native controls exercise source exclusions, rule-off, actual stun, and 300 resisted Bash attempts. This is controlled engine validation, not a complete raid encounter, real client session or manual player acceptance.

The harness explicitly arms casting state and invokes `CastedSpellFinished`; it does not exercise initial `CastSpell`, fizzle, spellbook/era acquisition, a client timer or player UI. Group/pet/future-spell selection, silence and manual cancellation retain separate source/extracted-test and manual-QA coverage; the 25 native pairs are single-target healing controls, not native proof of those other paths.

Formula tests call the actual native healing function at Healing Amount 0/100/250/750. Separate actual sympathetic application tests verify the 5% share, 48-point cap, two-point overheal and worn-effect precedence. Formula-level values and full timed-cast values are reported separately. Equal buff-on/off totals in this fixture establish preservation only; they do not prove a positive end-to-end sympathetic contribution. Native source-delivery controls and the extracted engine tests complement each other rather than claiming every synthetic call is a legal gameplay cast.

An attempted synthetic `CommonDamage(nullptr, HandToHand)` control crashes the unchanged baseline's existing packet path (`attacker->GetOwner`). It was removed from native execution, with no gameplay modification. Null-attacker exclusion remains covered by the extracted predicate tests. Earlier measurement receipts/raw outputs are retained under `measurement-history-1` when the final probe adds explanatory metadata or corrects cache-scope wording.

## Exact target bindings

Full SHA256 values are recorded in the adjacent `*-baseline.json`, `*-candidate.json` and `*-measurement.json` files; these prefixes are for reading only.

| Target | Current baseline zone | Candidate zone | Current item cache | Current spell cache |
| --- | --- | --- | --- | --- |
| LocalDev | `f48924f19aca1067` | `1e89d3bf91b2c2c6` | `9bd8cd2047f5356b` | `81ef565bcd7d4b6c` |
| Production | `b58d6d6dc5442719` | `0d41b6bff045f006` | `968c5408d8d71da0` | `b3f795a4fd8ecd24` |

The caches intentionally remain target-specific. No effort was made to erase the existing Mana Blaze cache difference. Each source patch is `45547b5b527f786fc937157c95a3a7f9bb2aad8073cd613d004e7b1d2bfc8f6c`; the shared canonical class catalog is `e0fc9829099e79194297d56adf4e243abb44866a7e376e951f4d252b9a6cb082`. Local and production patched attack-source hashes differ because their retained source histories differ.

## Observed native comparison

Each target pair contributes 50,000 attempts/completion checks (25,000 baseline and 25,000 candidate), plus formula/helper and source-control cases. The final measurement receipts are the authority for passed status; the earlier production run with historical unused item definitions is retained only as preliminary evidence.

Representative Paladin results with forced Healing Amount 250, Channeling 200, and 100 attempts per mode:

| Pressure | Baseline landed | Candidate landed |
| --- | ---: | ---: |
| Stationary, no hits | 100 | 100 |
| Four ordinary melee hits | 75 | 100 |
| Eight ordinary melee hits | 68 | 100 |
| Movement alone, 0.2 units | 85 | 85 |
| Movement plus eight hits | 68 | 85 |

All 25 candidate pairs land every stationary no-hit/four-hit/eight-hit attempt. Candidate movement plus hits has the same landing rate as movement alone. Actual stun interrupts both binaries. With stun resistance forced high to isolate the failed-stun Bash branch, ongoing casts survive 183/300 baseline versus 300/300 candidate attempts. Item delivery, AA-marked casting, unmatched gem, rule-off, self damage, invalid spell-zero damage and ranged-hit controls retain their old behavior.

For Paladin Greater Healing, the direct native formula yields 350/700/1,225/2,975 healing at forced Healing Amount 0/100/250/750, identically before and after; mana remains 115 and calculated cast time 3,000 ms. The full timed-completion fixture at Healing Amount 250 lands 925 HP per successful Greater Healing in both binaries. These are different measurement entry points and are deliberately not presented as interchangeable values. Minor/Light/Healing/Salve timed completions at the same forced stat land 270/377/612/31 HP respectively, unchanged.

The actual sympathetic application helper yields 17/35/48/48 HP for those Greater Healing formula amounts, respects a two-HP missing-health limit, and contributes zero when the worn-heal precedence flag is present. Both shipping paths preserve these results. Sympathetic-buff-present versus absent timed-completion totals are equal in this fixture; this does **not** establish a positive end-to-end buff contribution. No gameplay change was made to force the fixture to demonstrate one. Buff selection and ordinary client delivery remain explicit in-game QA, alongside the separately preserved native helper behavior.

Commands from this checkout (Docker access required):

```powershell
python -B docs/combat/direct-heal-channeling/native/build.py --target local --phase baseline
python -B docs/combat/direct-heal-channeling/native/build.py --target local --phase candidate
python -B docs/combat/direct-heal-channeling/native/measure.py --target local
```

Repeat with `--target production`. Successful build receipts cannot be overwritten. For another independent release, choose a fresh isolated stage and authenticate its then-current retained input receipts first. Packaging must bind the actual candidate, exact target cache pair, raw-result hashes and the final measurement receipt; a preliminary or historical-cache run is not a deployment gate.
