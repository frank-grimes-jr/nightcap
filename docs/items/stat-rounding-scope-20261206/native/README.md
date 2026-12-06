# Native reward contracts

The corrected headers restore authored AC, attributes and heroics. Their HP,
Mana, HealAmt and SpellDmg expectations follow the reviewed augment and scaled
item scope. The generated contracts remain strict for every other guarded field.

`build.py` uses the existing `nightcap-qa-build-20261127` compiler container and
writes to `/tmp/nightcap-item-stat-rounding-scope-20261206-v2/{production,local}`.
It verifies the retained source, object and library manifests before compilation.
Each environment recompiles its unchanged `dungeon_service.cpp` and must
reproduce the complete baseline zone byte for byte. The candidate then compiles
the same unit with fresh VFS mappings for `dungeon_contract.h` and
`last_lantern_catalog.h`, retaining the other 143 native link inputs.

The production baseline is the December 6 Twin Grip direct-equipment zone
`e2fb73af4ffc887ec678a91a417c1ce3d4c6026180c97840a0f69e74517b9f14`.
Its December 5 predecessor `54b97db7` is also reproduced in the separate
`historical` directory. Current Twin Grip AA, inventory, client, packet and GM
command objects are carried forward from their exact manifests. The LocalDev
baseline is `f323b1d66ed621a9ba6fe26a184a1d794dfea678892e4efcea6fe7e244a9d811`.
Each baseline uses its own source tree, PCH, libraries and link/strip recipe.

Run from this checkout after confirming the runtime baselines and frozen headers.

```powershell
python docs/items/stat-rounding-scope-20261206/native/build.py --target production --verified-baseline
python docs/items/stat-rounding-scope-20261206/native/build.py --target local --verified-baseline
```

The first stage in `/tmp/nightcap-item-stat-rounding-scope-20261206` freshly
compiled and exactly reproduced both baselines. Its baseline objects also equal
the retained shipping objects byte for byte. It then failed while parsing the
pretty JSON VFS for the corrected-header helper. Independent empty-input compiler
probes reproduced the failure and accepted compact JSON. The v2 stage uses that
serialization and verifies the complete pinned first-stage request, payload,
baseline object, baseline zone and former header mappings before copying only
the verified baseline object. It relinks that object and requires exact baseline
reproduction again. Both helper-test arms and the candidate object compile anew.
`baseline-continuation.json` preserves this evidence; no candidate object is
reused. The immutable request guard rejects changed payloads in an existing
stage directory. Omitting `--verified-baseline` performs a fresh baseline compile
and requires a separate fresh stage when the existing request differs.

After successful native compilation, prepare the paired operator's receipts:

```powershell
python docs/items/stat-rounding-scope-20261206/native/export.py --target production
python docs/items/stat-rounding-scope-20261206/native/export.py --target local
```

The exporter verifies the completed receipt, binary and validator hashes,
executed build-source snapshots, frozen corrected headers, authenticated runtime
baseline and original catalog inputs. It retains the raw compiled layout and
adds a separate `item-layout-operator.json` with signed `b`/`i` field formats.
The layout receipt binds that projection to the original native layout, item
header, unchanged shared-memory loader and each environment's baseline zone.
`operator-build.json` provides the paired cache/data operator's compact contract.

`prepare.py` reads the frozen former and corrected headers. Its C++ fixture uses
the actual compiled `EQ::ItemData` and the actual guard functions for all 441
Dungeon and 128 Lantern items. Both header versions must accept their own item
definitions and reject incompatible corrected or former definitions. Every
guarded numeric, boolean, string and item-ID field is independently mutated and
must fail the corrected guard. There are 487 changed definitions and 60,407
negative mutations per environment.

The matching `cache_validator` reads a real shared-memory item cache, checks its
bounds and native item layout, resolves all 569 required IDs, and applies the
compiled guards plus the Dungeon item flags used during admission. Its invocation
is `cache_validator /path/to/shared/items`. Actual candidate-cache verification
belongs to the paired environment preparation. Standalone guard tests establish
the compiled expectations independently of that cache.

Full native outputs, executed source snapshots, old and new headers, logs and
link manifests are exported to
`artifacts/item-stat-rounding-scope-20261206/native/{production,local}`.
Compact build receipts live beside this guide. Native success includes exact
baseline reproduction, positive and negative guard checks, equal before/after
ItemData layout, dynamic symbol resolution and rejection of missing configuration
before a database connection. Runtime installation, matching data/cache checks
and in-game equipment/encounter acceptance have separate release evidence.

Both isolated builds and exported artifact audits passed on December 6, 2026.
The final input checks retained all 143 other link inputs. The native helpers
passed all 569 contracts and 60,407 mutations in each environment; layout,
dependency resolution and missing-configuration startup checks also passed.
The corrected header hashes were checked again during export and final audit.

| Environment | Reproduced baseline | Candidate zone | Compact receipt |
| --- | --- | --- | --- |
| Production | `e2fb73af4ffc` | `a5409882e478` | [build-production.json](build-production.json) |
| LocalDev | `f323b1d66ed6` | `f48924f19aca` | [build-local.json](build-local.json) |

[final-native-audit.json](final-native-audit.json) binds the complete zone hashes,
source fingerprints, native receipts, typed layout receipts and operator exports.
The matching validator is
`f39eb95944e4cb0bf8673596d1a99b82691f310541ea6b537d9af53ca40bc9b1`
in both environments. These are build results; this work did not install binaries,
change runtime data or establish player acceptance.
