# Personal expansion progression

Implementation candidate. Not installed on test or production. Yael's separate
restoration is already deployed; it does not itself enable personal progression.

The owner selected full personal progression: expansion zones, level cap, normal
spells and the permitted AA pool. Server release remains the upper bound.
[ADR0082](../../adr/0082-personal-era-progression.md) defines the contract.

## First quest

At level50, speak to the Ancient Chronicler in East Commonlands and select
progression. **The Road to Kunark** appears in the ordinary Quest window. Defeat
Nagafen, Vox, Master Yael and either Innoruuk or Cazic-Thule, in any order, then
hail the Chronicler. Accept the quest before the kills. Phinigel is not required.
There is no separate item, XP, currency or stat reward.

The public spawn routes count. The corresponding personal Raid objectives can
also count when their committed encounter records prove the kill; Grind does
not. Yael remains public-only. Eligible credit requires a living, connected,
non-GM level50 player within200 units with the objective active. Pet-assisted
kills count. Ordinary generated NPC copies do not qualify; trusted operator
recreation of the actual approved spawn is not distinguishable from that route.

Completion is earned per character and must be saved successfully. A failed
final save keeps a checkpoint: keep the quest and hail the Chronicler again.
Completion while the server is Classic does not open Kunark early.

## Compatibility and release policy

The manifest preserves1,306 canonical normal spell IDs with a class requirement
between1 and50, plus the two learned Cairnwright spells. All1,308 IDs exist in
both current server databases. Held-class requirements remain separate: an ID
available to one class at20 does not grant it to another class requiring55.
Existing books, early scribing, item effects, procs, sympathetic healing and AA
casts retain their separate paths. Ordinary use checks the personal and server
level ceiling without deleting stored spells or earned levels.

The2,112-rank production AA policy retains its existing requirements, prices,
ownership and effects. Stock expansion flags are not their personal-era policy.
The current level50 requirement for Dimensional Armory remains; other approved
ranks retain their current minimums. This is a compatibility baseline, not a
claim that those spells or AAs originated in original Classic EverQuest.

The retained LocalDev AA object uses an older1,845-rank compiled allowlist. All
of those IDs are in this compatibility manifest. The scoped test build preserves
that existing implementation rather than silently replacing it with production's
AA source. The manifest cannot grant a rank rejected by the underlying policy.
Production-policy tests and actual LocalDev availability are distinct evidence.

The manifest currently marks only Classic release-ready. Before releasing Kunark,
review its spell/AA additions and next progression quest, regenerate the native
policy, and validate the paired release. Unreviewed eras fail the declarative
era preflight. Introducing AA ranks with a later personal era also requires
reprojecting usable ranks, bonuses and AA UI when permission changes; this first
release preserves the existing era0 pool and does not certify that future path.
Before era6, approve an obtainable legacy Yael objective route;
his current public spawn ends at era5. Do not run historical apply-era lifecycle
commands against the production-matched runtime without the maintained release
operator and current deployment instructions.

Credentials use exact persisted completed-task rows. A failed first lookup grants
no later expansion; a transient lookup failure can retain previously verified
completion. Successful absence clears the cached result. Administrative removal
can take up to30 seconds to be observed, or a supported explicit invalidation.
No automatic level reduction or old-player database restoration is permitted.

## Required in-game test spike

Run on the installed test candidate using an ordinary level50 character; use a
separate staff character for controlled fixture setup. Do not alter production
timers or real players to accelerate these checks.

1. Hail Chronicler999220 at public East Commonlands spawn3266022. Verify existing
   journal, class selection/release and SSF dialogue; choose progression. Confirm
   task9840 and four parallel objectives in the Quest window. Below50 is refused.
2. Kill public Nagafen32040 in Solusek B, Vox73057 in Permafrost, Yael39138 in The
   Hole and either Innoruuk76007 in Hate or Cazic72003 in Fear. Each increments
   only its own objective; either god completes the same fourth objective.
3. Check pet-assisted solo credit and nearby eligible party credit. A dead,
   distant, underlevel, GM or unassigned character receives no credit. Copies
   without the approved spawn route and private Yael receive none.
4. In controlled Raid runs, verify matching personal boss objectives can count.
   Grind, unrelated runs and a global-only boss record cannot substitute.
5. Before all kills, hail cannot finish. After all kills, hail records completion
   and removes the active task; completed history survives zoning and relog.
   Confirm task does not offer again. Exercise a simulated database failure only
   in the isolated test fixture and verify retry without a premature unlock.
6. With server Classic, completion retains level50 and denies Kunark. In an
   isolated configured future-era test, compare earned and unearned characters:
   zoning, login from a gated zone, bind evacuation, XP cap, normal spells and
   AA eligibility must obey both personal and server limits. Saved bind remains.
7. Recheck representative fast heals/Greater Healing, songs, disciplines,
   Cairnwright, AA casts, item clicks/procs and sympathetic healing. No strength,
   cast-time, rank or custom encounter changes are intended.

Automated source/SQL/native evidence and deployment receipts are recorded
separately. None substitutes for these visible player acceptance checks.
