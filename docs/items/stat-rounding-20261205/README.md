# Existing stock and custom item stat rounding · December 5, 2026

Installed and independently verified on LocalDev and production. Player acceptance remains open. The owner explicitly extended the December 4 policy to
stock and custom equipment and augments, including copies already equipped or
stored. This supersedes the earlier custom-stat exclusion for this scoped pass.
It does not authorize changes to custom encounters, effects, acquisition or lore.

Positive AC, HP, mana, Heal Amount, Spell Damage, seven ordinary attributes and
the twelve currently used heroic stats round upward to the next multiple of five. Zero and
negative values stay. Weapon damage/delay, effects, sockets, percentage bonuses,
item identities and every inventory-instance field stay. No missing stat is added.
Existing native-boundary values such as 126/127 attributes are preserved rather
than overflowing their signed 8-bit storage. Preexisting invalid native values
are separately listed; rounding neither amplifies nor silently repairs them.

The separate heroic-corruption field was also checked: it is zero on all 269,661
initially audited eligible definitions and therefore needs no change. The newer
production AA baseline adds one eligible, statless ring, which stays unchanged.
The 24-field migration covers
the twelve currently used primary/resistance heroic fields. Any future content
introducing heroic corruption must explicitly extend the generation policy and
its typed-cache tests; this release does not introduce that stat.

The scope is all valid equippable item definitions and augments, regardless of
quality, source audit inclusion or acquisition date. It includes definitions held
for later expansions; it does not unlock them. Statless ornaments remain statless.
Updating shared item definitions reaches old and new copies alike after the item
cache and game runtime refresh. No inventory rewrite, replacement, regrant or
player snapshot restoration is needed. Buffs, recommended-level scaling and other
percentage calculations can still produce uneven character totals.

## Verification and release boundary

Current operational procedure: [runtime and evidence guide](RUNTIME-RELEASE.md).
The original `ops/PAIRED-RELEASE.md` remains an immutable operator specification,
not authority for replacing the newer production AA baseline.

`capture.py` reads public item definitions only. `capture_preimages.py` captures
complete-row canonical hashes plus the numeric projection; no account, character
or inventory tables are queried. `generate.py` creates guarded forward/rollback
SQL in compressed artifacts. Every target locks and verifies its complete row
before any update; any late mismatch rolls back the whole transaction. Only the
24 listed stat fields can be assigned. Source policy lives in
`tools/item_stat_rounding.py`; the fresh tier bootstrap applies it last, after the
historical models and reviewed overlays. Standalone content regeneration must
apply this final policy and use a fresh guarded release for live data.

The current production December 5 THJ AA source and signed client remain
authoritative. The initial data-only activation held safely on LocalDev because
compiled dungeon and Last Lantern reward checks require matching rounded
expectations. The completed release pairs those native contracts with the item
data and preserves the newer production AA implementation and signed client. See `AA-BASELINE.md`
for separate native-base, rounding-delta, capture and packaging provenance.
The original 420 native cases predate this AA release; supplementary native
validation against the new AA baseline is recorded separately in `balance/current-aa/`.
Native loadout tests, isolated migration/cache rehearsals and deployment receipts
are separate evidence. Player acceptance remains open until observed in game.

### Initial LocalDev hold

The first LocalDev activation matched all approved item rows and the rehearsed cache,
then failed before admission opened. All 51 schema checks passed; 58 of 671
content checks rejected old custom-item stat literals. The other 613 content
checks passed. Native dungeon access and Last Lantern also consume strict reward
expectations, so changing only the Python verifier would leave gameplay broken.
The v1 package and receipts remain immutable. Guarded inverse recovery restored
the previous item definitions without restoring player snapshots. The subsequent
paired release regenerated the strict native contracts, passed their regression
tests and completed independent runtime verification. See `contract-failure.json`,
`local-verified.json`, `ops/production-verified.json` and `RUNTIME-RELEASE.md`.

## Player QA

1. Reconnect after the announced refresh and inspect Palwar's existing equipped
   and bagged items, without acquiring replacements. Check Valorium bracers and
   chestplate, Maestro's Requiem, Rucksif's mantle and socketed augments.
2. Expect resource examples 46→50, 23→25, healing/spell damage 11→15 and 7→10,
   ordinary attributes 13→15 and small positive heroics 1→5. Preserve127 exceptions.
3. Verify the same augments, charges, attunement/training progress and item quality
   remain. Move an item between bag and worn slot, camp/reconnect and inspect again.
4. Verify damage/delay, focus and worn effects and percent bonuses are unchanged.
5. Compare healing and survivability using the same buffs and AAs against Nagafen
   in Nagafen's Lair (soldungb) and Cazic-Thule in Plane of Fear (fearplane).
   Greater Healing's formula remains unchanged; increased item stats can improve it.
   Record deaths, timeouts, mana use and crowd control, not just tooltip totals.

The wiki source must describe this extension and refresh overlapping custom item
catalog values after deployment. Public publication is a separately verified step.

## Completed release evidence

Deployed to LocalDev and production after paired native reward-contract tests, forward/replay/rollback rehearsals, full typed-cache/content checks and independent post-open verification. Both runtimes have 12 verified workers, open admission and zero checked native/quest/database errors. The 420 pre-AA combat cases are historical evidence; a separate 36-case current-AA matrix completed against the AA shipping baseline, with outcomes and limitations retained in its report. Four additional controlled Mana Blaze cases verify native landing and resource scaling; interrupted raid casts are retained separately. Production preserves the current AA world, loader, client and character data. Player acceptance and public wiki publication remain open.

See `local-verified.json`, `ops/production-verified.json`, `production-paired-v7-prepare-status.json` and `balance/current-aa/matrix-result.json`, `balance/current-aa/mana-blaze-result.json` and `balance/current-aa/RESULTS.md`. Each environment changed 216,965 definitions. LocalDev verified 324,798 cache records (107,833 unchanged); production verified 324,799 (107,834 unchanged), retaining the additional AA-release item. These are separate environment receipts, not identical cache snapshots. `balance/RESULTS.md` retains the historical pre-AA measurements. No universal build parity, all-content solo or player-acceptance claim is made.

Source roles remain distinct: rounding delta `e49a47ba8f0f845341b23c0a5698176b244cb93b`; retained AA native base `32313f239e7a385b71d6095b8b42b5d07689904a`; live AA evidence `7339d404990a5631cfc3f9787888570dc1be65ba`; reviewed packaging `4c4e7ce1a5124e50bbb51ac1eb0ffa5f54934fbc`.
