# Broad spell acquisition audit — December 6, 2026

The all-class pass found **no confirmed current-Classic acquisition defect**
that justifies a gameplay change. It verifies the existing approved hub pool
and resolves the earlier review flags without importing triggered effects,
silently changing class ownership, or bypassing expansion-earned rewards.
This is an audit/tooling release, not a spell-content deployment.

## Accepted scope and result

The owner requested broad acquisition review, confirmed fixes only, preservation
of expansion unlocks/custom content, then test/main/production after validation.
The work began from main87b5549f093c3f2c3ef8114e27f6b862e35bd72e.
The earlier pinned THJ archive has2,956 class/spell rows across all16 classes;
it is incomplete and does not establish an authoritative per-expansion catalog.

- All1,747 approved class/item paths across all16 class merchants pass static
  item/class, canonical level, merchant, complete spawn-group and zone/era checks
  on fresh LocalDev and production captures. These include1,693 THJ hub pairs.
- The78 earlier review rows are individually accounted for in the disposition
  ledger. Existing nonhub routes resolve24 discipline memberships; Rage Axe
  retains its later dropped acquisition. Identity review accounts for46 rows.
- Six priest-heal scrolls (seven class memberships including Beastlord Spirit
  Salve) remain unproven current-era additions. Their definitions and historical
  THJ references do not establish a Classic unlock. See the prior
  [source evidence](../thj-availability-20261206/SOURCES.md).
- Bind/Jolt aliases, stock Shadow Knight pets and item/AA/trigger effects are
  distinguished from absent player spells. Existing alternatives do not imply
  identical THJ power, mana costs or pet statistics.

See [hub verification](hub-review.md), [discipline routes](discipline-routes.md),
[identity review](identity-review.md) and [validation receipt](validation.json).
Unconfirmed custom definitions, class extensions and unusual spell identities
remain explicit research candidates; this is not a claim that every THJ spell
is present or that all future-expansion routes are certified.

## Tooling correction and regression checks

The original capture selected only merchant NPC spawn entries. That could hide
a nonmerchant NPC competing in the same group. The capture now includes every
entry in those groups, records its own source fingerprint and declares coverage.
The broad verifier rejects partial captures, conditional/random/restricted paths,
wrong class masks, missing approved stock, zone/ruleset drift and unreviewed eras.
It checks original class levels rather than widened compatibility fields.
The context supplement records actual Expansion:CurrentExpansion and zone
rulesets, not just the client's all-expansion bitmask.

The20 focused regressions pass. Fresh captures contain40,757 spells,11,719
scrolls,33,306 merchant rows,866 relevant NPCs,3,046 complete-group spawn entries
and2,988 spawn placements per environment. All acquisition tables agree.
The existing Mana Blaze11069/11070 duration-formula difference remains untouched.
Captures are separate read-only SELECTs, not a locked transaction snapshot.

Reproduce from this checkout:

```powershell
python -m unittest tools.tests.test_spell_capture_scope tools.tests.test_spell_acquisition tools.tests.test_spell_availability_audit
python tools/audit_spell_availability.py --environment local --output artifacts/fresh-local.json
python tools/capture_spell_acquisition_context.py --environment local --output artifacts/fresh-local-context.json
python tools/verify_spell_acquisition.py --capture artifacts/fresh-local.json --context artifacts/fresh-local-context.json --matrix docs/spells/thj-availability-20261206/local/class-spells.csv --output artifacts/fresh-local-verification.json
```

Use distinct output paths to retain earlier evidence; repeat with production.
The verifier intentionally rejects later eras until their stock policy and
acquisition evidence are reviewed. Do not loosen it to make an era pass.

## Release and player QA boundary

No SQL, native binaries, runtime rules, client package, spell strength, prices,
custom content or vendor stock changed. Greater Healing remains intact. There
is nothing to install or restart on the game servers; read-only checks against
both environments are the runtime validation for this audit. Branch promotion
records are separate from gameplay deployment and owner acceptance.

For manual acceptance, use ordinary characters holding each class at a legal
level. Visit the16 East Commonlands class vendors, buy/scribe or train a spell
or tome appropriate to each class, and verify below-level/no-held-class rejection.
Exercise early and level50 examples, then release/re-add a secondary class.
For nonhub routes, follow the named NPCs/zones in discipline-routes.md and
purchase/train the exact tomes. Dynamic spawn state, faction behavior, client
purchase/scribing and visible casting are not established by static evidence.

Wiki impact review: no player-facing behavior or catalog value changed, so no
new public release announcement or article edit is warranted. Home, Features,
guides, commands, item/zone catalogs and release labels retain their current
content. check_refresh reports the inherited source-review backlog; no unrelated
ledger was advanced and no publication is claimed. Prior direct-heal release
owner QA and public wiki publication remain separate pending work.
