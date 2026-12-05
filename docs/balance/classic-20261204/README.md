# Classic balance pass · December 4, 2026

Merged to main in PR548 and deployed on LocalDev and production. Both runtimes
are reopened with twelve stable workers and zero native/quest/database errors.
Exact receipts and remaining acceptance boundaries are in `release-status.json`.
The owner authorized promotion and deployment after validation. That authorization
does not establish player encounter acceptance.

## Scope

Improve earned Classic healing and physical progression together. Preserve custom
item/spell/quest/encounter definitions, Greater Healing's strength, AA ranks and
earned ownership. Newly authored stock resource/spell-stat amounts use multiples
of five; percentage-derived combat output can remain fractional or irregular.

The first Light Healing candidate raises its original direct-cast item-HA floor
from 100% to 125%. Minor Healing remains 100%. Existing greater bonuses, level/item
eligibility, crits and heroic WIS ordering remain. Procs, clicks, skills, periodic
healing, other spell IDs and Greater Healing are unchanged by this code delta.
The actual-method regression covers HA 0–750 and exclusion/preservation controls.

Two current-native controls confirmed class-order bugs. Kick could consume its
activation without damage for a trained Paladin/Warrior; its qualifying-class gate
now checks held classes. Frenzy's extra-round rolls now recognize held Berserker
in both client entry points. The native same-stat Frenzy branch control uses an
explicitly synthetic primary-class comparison; it is not a legal Human Berserker
creation example. Skill caps, existing chances, Monk routing, shared cooldowns
and the Frenzy riposte exclusion remain. Both added regressions went red on the
old behavior, then the 21-case actual-handler suite passed with the corrections.

Stock item policy is generated from fresh public production captures, pinned stock
identity/numeric vectors and verified current acquisition. Full rows are guarded;
only approved HP, mana, HA, SD and heroic STR fields may change. Existing custom
focus/worn effects, weapon ratios, procs, sockets and restrictions are preserved.
The current candidate and exclusions are recorded in `item-policy-summary.json`.
The final proposal changes 2,614 definitions across 702 families. Original stock
STR of at least 5 earns heroic STR floors of 5/5/10/10 across Normal, Polished,
Exalted and Ascended, preserving stronger existing values. Native option D was
selected over more aggressive floors: one-seed raid component controls improved
Paladin/Warrior weapon-and-skill DPS by 38% and Rogue/Warrior by 47%, while the
already strong Warrior/Monk improved 8%. These are selection measurements, not
five-seed encounter acceptance. Final five-seed measurements and remaining build
gaps are in `melee/RESULTS.md`; native preservation controls are in
`native/final-summary.json`. Player encounter acceptance remains open.

Wisdom-bearing stock gear gains Heal Amount; Intelligence-bearing gear gains Spell
Damage. Missing role-appropriate mana and HP receive bounded progression floors.
Positive HP, mana, HA and SD round upward to multiples of five. Full policy:
`9671fe4ccc3829579d49609003ee9702e968183ba7962fa22422e40c23b7cd1a`.
Two quest families with unverified ingredient routes remain excluded. Custom
definitions, stronger existing values and weapon damage/delay remain unchanged.

`config/classic-stock-stats.json` also records the explicit approved stock targets
for future generation. The historical stock model remains available for provenance;
the guarded current overlay accepts complete old or approved vectors, rejects
unrelated drift and avoids feeding the improved Normal stats back into tier math.
Active forging and loot use cached database definitions. Later-era unlisted item
families are untouched, while these earned Classic-origin stats persist.

## Evidence and boundaries

- `intent.json`: scope, authorization and preservation requirements.
- `production.json.gz`, `equipment-paths.json.gz`: dated public content captures.
- `equipment-paths-review.json`: current recipes, component routes and quest proofs;
  unavailable ingredient paths are held rather than assumed reachable.
- `profiles.py`, `profiles.json`, `creation.tsv`: conservative current drop routes,
  real legal creation stats and actual selected AA costs. No optimal-build claim.
- `augment_cases.py`: current raid hosts and unchanged released augments. Ordinary
  duplicate augments use the actual DisableLore rule; raid chest placement remains
  restricted. Native legality checks are mandatory.
- `native/`: current-source diagnostic build and private empty-player fixture.
- `melee/`: weapon/skill/proc channel measurements and full native AI adapters.
- `migration.py`, `rehearse_items.py`: full-row forward/rollback SQL, idempotence,
  missing-row and concurrent-drift transaction refusal in a separate items-only DB.

The initial AC baseline was reproduced, then Item Attunement shipped concurrently.
Final validation must use its successor zone
`cc1dfc09331f9fc91e18d9c73579c5a9bbf915bf7fb32bef77e36889d5d8920c`
and preserve the matching client/world/runtime. Earlier 6652 build evidence is a
predecessor control only. Final measurements use fresh processes per case pair;
the first multi-case pressure matrix is preliminary evidence, not the promotion
gate. Raw outputs and exact inputs are retained in task artifacts.

Controlled incoming attacks do not model all NPC AI, bash, raid AEs, adds or room
execution. Full native arena tests add real AI and combat dispatch but still lack
human movement, complete zone scripts and player acceptance. Keep deaths, timeouts,
resource exhaustion and unsuccessful casts in the results.

## Rollout and documentation

The feature must pass dev/test checks and LocalDev validation before the authorized
main/production release. Dev/test have separate historical baselines; preserve
their unrelated work and promote the scoped feature delta, not their entire tree.
The production artifact must retain current main's deployed features.

Item changes require guarded SQL and regenerated matching item caches; the healing
code requires a rebuilt zone and supported runtime restart. There is no new rule
or spell-data/client download in this candidate. Preserve the current signed client
and other native binaries. Never restart production by killing a zone child.

Wiki source, CHANGES/status and installed knowledge review remain part of this
release. A repository wiki edit is not public publication.

Exact player checks are in [QA.md](QA.md). Deployment receipts will record completed
steps separately from those open acceptance checks.
