# Restore Master Yael — December 6, 2026

Owner request: restore Master Yael and his loot as a prerequisite to the proposed
quest-window expansion unlock. Phinigel is excluded from that proposal. This
change restores the encounter; it does not silently implement or award the
separate expansion achievement.

## Constraints and sequence

1. Capture current NPC39138, spawn, loot and item relationships from both servers.
   Establish placement/respawn from retained source and native map evidence.
2. Restore one public Hole39/version0 encounter with exact guarded SQL. Reuse
   existing correct loot and scaled definitions; add only confirmed missing loot.
   Preserve the active no-death-touch behavior, item stats and custom content.
3. Exclude Yael from managed Hole Grind/Raid spawn selection. Preserve Irslak,
   objectives, rewards, existing runs and all other population. Compile and test
   the minimal native change against the actual shipping baseline.
4. Rehearse forward/replay/drift/rollback on isolated public-data fixtures. Verify
   real placement, spawn eligibility, loot relationships and managed isolation.
5. Promote through dev/test with explicit player QA. Install only a validated,
   paired native/data release using current runtime evidence and fresh backups.
   Main/production follow the applicable owner approval boundary; old releases
   and previous player-logoff statements are not current maintenance evidence.
6. Update CHANGES, status, milestone, installed knowledge/fingerprints and affected
   wiki source. Public publication remains separately authorized.

## Acceptance

- Yael naturally appears in the public Hole at a valid reachable location with
  the intended Classic loot and existing special augment eligibility.
- No duplicate, later-era replacement or overlapping custom boss is introduced.
- Managed Hole retains exactly its existing Irslak progression and encounters.
- No player inventory, task, corpse, timer or unrelated saved-state restoration.
- Data/native tests and actual runtime installation are reported separately from
  owner-visible encounter, loot and quest-window acceptance.
