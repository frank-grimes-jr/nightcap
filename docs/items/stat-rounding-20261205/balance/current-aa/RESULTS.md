# Current-AA rounding interaction validation — December 5, 2026

**Completed: 36 paired native raid/direct cases, plus 4 separately recorded controlled native Mana Blaze landings.** No confirmed rounding-specific formula regression was found. This supplement changes no server AA ranks, spells, combat formulas, custom content, services, or client files. Deployment and player acceptance remain separate release evidence.

The earlier 420 native cases retain their historical pre-AA scope. These new cases use the actual current-AA production engine objects and headers, baseline zone `1e116cbbc9bde7ac1ba580d737704d078cd6e89b130f9fbff479e1fcd026feef`. The diagnostic executables are never deployable server replacements.

## Findings

Greater Healing retained its strength and base 3,000 ms cast time / 115 mana cost. No sampled direct healing or damage mean decreased. The three profiles each purchased exactly **200 AA points**, with the same purchases before and after rounding. Native class, equipment, socket, lore, level and AA prerequisite/purchase gates remained active.

| Synthetic public loadout | HP before → after | Mana before → after | Greater Healing mean before → after | Light Healing mean before → after |
|---|---:|---:|---:|---:|
| Augmented PAL/WAR | 6,485 → 7,235 | 5,927 → 6,976 | 2,513 → 2,520 | 466 → 468 |
| Same gear, PAL/WAR/WIZ | 6,485 → 7,235 | 5,927 → 6,976 | 2,513 → 2,520 | 466 → 468 |
| Pre-raid WAR/CLR/WIZ | 3,130 → 3,280 | 3,984 → 4,267 | 1,751.98 → 1,751.98 | 325.18 → 325.18 |

The augmented loadout's native healing stat moves from 598 to its existing 600 cap. Its spell-damage stat remains 455. The pre-raid healing/spell-damage values remain 305/315; Superior Healing's sampled mean remains 3,004.41. Ice Comet's sampled means also remain unchanged. These are derived combat values, not promises that every total becomes a multiple of five.

Every Tenacity raid case actually activates rank 6. Its immediate level-50 contribution remains **+1,000 maximum HP and +1,136 current HP**, before and after rounding. The larger underlying gear pool does not multiply those fixed AA amounts.

### Mana Blaze: actual landed damage, separately tested

The raid controller's single rank-3 Mana Blaze attempt starts in all 12 relevant raid cases but is interrupted before damage in every one. A cast start is not a successful landing. Four additional native controls therefore use the same purchased ranks and equipped gear against the captured Nagafen NPC while omitting NPC processing/AI and terrain, allowing an uninterrupted cast through the actual AA, spell, mana and `Damage` code paths.

| Loadout | Maximum mana | Actual mana spent | Actual NPC HP damage |
|---|---:|---:|---:|
| Augmented PAL/WAR/WIZ, before | 5,927 | 2,370 | 11,376 |
| Augmented PAL/WAR/WIZ, rounded | 6,976 | 2,790 | 13,392 |
| Pre-raid WAR/CLR/WIZ, before | 3,984 | 1,593 | 7,646 |
| Pre-raid WAR/CLR/WIZ, rounded | 4,267 | 1,706 | 8,188 |

All four native landings match `floor(maximum mana × 40%)` spent and `floor(spent × 4.8)` damage. The begin-cast packet remains 3,000 ms; each starts at virtual 50 ms and lands at 3,100 ms. The augmented loadout gains approximately **17.72%** Blaze damage alongside the proportional resource cost. This is a real intended power increase from the mana pool, not an unexpected second multiplier. It warrants player awareness and future encounter review; these controls do not demonstrate a raid kill or prove that the spell can reliably land under pressure.

### Raid-pressure results

Each arm contains 15 seeded, 120-second native Nagafen windows. Both before and after yield **14 timeouts, one player death, and no boss kills**. The death changes case: the pre-rounding WAR/CLR/WIZ Blaze seed 1 dies at 68.45 seconds and survives after rounding; the rounded WAR/CLR/WIZ Tenacity seed 3 dies at 36.3 seconds while its earlier counterpart survives. HP thresholds and timing change subsequent native RNG branches. This small sample is not a universal survivability guarantee or evidence that every individual fight improves.

## Scope and limitations

- Six direct aggregate cases contain 180,000 native spell samples in total. These call the actual effect/focus/resist/critical/cost/cast-time paths, before `HealDamage`/`Damage`; they do not certify full casting or proc lifecycles.
- The 30 raid cases run native NPC/client combat and spell processing, with a fixed heal threshold and one selected AA request. They omit player strategy, quest scripts, adds, pets and a comprehensive buff rotation. The loadouts are legal synthetic public examples, not certified optimal BiS builds.
- Rank-5 Abundant Healing is purchased where eligible on WAR/CLR/WIZ, but its triggered healing and sympathetic healing are not separately isolated or certified. Some native healing ledger calls report spell ID 65535, so totals must not be presented as exact proc attribution.
- The four controlled Blaze landings are deliberately separate from raid-pressure outcomes. Their passive target is suitable for formula/resource verification, not survivability claims.
- Current production's complete four-table AA catalog matches the fixture's schemas, row counts and full-row hashes. The native unrounded item/spell caches exactly reproduce production hashes `6956c155…` / `b3f795a4…`. Only the tested loadouts' approved 24-field vectors change between arms; the after cache is not claimed to be the entire rounded production database.
- The fixture begins with every non-public ownership table empty. Later synthetic multiclass/timer data exists only in its isolated database. No player-owned rows or private observed equipment are included in this supplement.

No AA retuning is justified by these results. Retain the outstanding in-game acceptance checks and expansion-by-expansion balance review. Wiki impact: verification evidence only; the parent rounding release should link the new scope without relabeling the historical 420 cases or claiming universal balance acceptance.

## Evidence and reproduction

- [Matrix receipt](matrix-result.json): all 36 cases, per-input/output hashes, selected-input hash, analysis hash and original diagnostic build binding.
- [Controlled Mana Blaze receipt](mana-blaze-result.json): four actual landings, resource/damage assertions and separate controlled build binding.
- [Original matrix build](build-result.json) and [controlled build](controlled-build-result.json): retained production object provenance and fixture-directory refusal checks.
- [Selected gear and AA ranks](selected.json), [paired analysis](analysis.json), [AA catalog comparison](aa-catalog-comparison.json), [public capture](capture.json), [empty-ownership fixture proof](fixture-result.json), and [export manifest](export-result.json).
- Public synthetic raw inputs, outputs and logs: `artifacts/stat-rounding-20261205/balance/current-aa/native-results.tar.gz`, SHA-256 in the export manifest. No database dump or binary is committed here.

The source scripts record the guarded isolated procedure. Build the matrix diagnostic without `controlled.in.cpp`; include that file for the separate landing diagnostic. `prepare.py` extracts only named public synthetic loadouts, `run.py` selects exact required AA prerequisite ranks and runs the matrix, `analyze.py` asserts preservation/coverage, and `controlled.py` verifies actual native Blaze landings. `export.py` preserves distinct build receipts and exports only allowlisted completed evidence. Earlier diagnostic setup/selection trials are retained separately in the disposable runtime and excluded from final receipts.
