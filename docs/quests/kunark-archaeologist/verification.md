# Archaeologist verification, December 20, 2026

Candidate based on main 107512d42. The running production game was checked
read-only. The preflight found all 44 source templates, no occupied content
IDs or incompatible loot owners, all stock item inputs, the personal-era
plugin, no matching numeric script overrides, and no existing claim on
title set 112. These observations precede installation.

## Coverage

- 42 hand-in steps across ten routes resolve to 41 distinct exchanges.
  Dajrool accepts a bracer once per physical journal. Five combinations
  have explicit bag IDs, no skill requirement, guaranteed success and
  container replacement. Recipe flag quest=0 matters because the server
  suppresses normal recipe output when quest=1.
- 114 item IDs cover 42 stock rows and 72 additions. 67 hunted inputs have
  99 sources. Preserve 17 stock sources, add 36 rows to 23 existing loot
  tables and 46 to the dedicated tables of 30 new enemies. New entries
  keep the ordinary roll policy. Rates are raw per-roll percentages. They
  do not predict guaranteed drops or the duration of a playthrough.
- New goblin page and canine sources exclude templates shared with Droga.
  Both Stone Caller scrolls and the black ore use a dedicated Hole enemy.
  The Lamenting Spirit provides golden silk. These isolate the drops from
  unrelated elementals. Existing Kedge mermaid spawns are unchanged.
- All 50 new homes passed floor, clearance and anchor visibility screening
  on QA copies of the LocalDev maps. The 250 floor samples found a maximum
  spread of 0.84 units. Verify approach paths, NPC appearance and combat
  in game. See [world data](../../../config/kunark-archaeologist/world.json).
- 21 focused Python checks passed. The staged Perl handlers passed 1,133
  simulated assertions across two full completions, rejects, disabled
  access, title retry, exact items, quality variants and firsts. DBI/SQLite
  represents the receipt API. Native client calls are test doubles.
- Regression checks passed for the 90 existing Kunark earned trades using
  copies of the deployed quest scripts, plus 217 waypoint, travel and epic
  assertions. Pass the installed quest root to `kunark_earned.t`.
- Two isolated MariaDB forward/verify/inverse cycles passed. Confirmed
  rejection of collisions, partial-write faults, replay, drift and active
  receipts. Twenty synthetic character completions produced ten firsts.
  The before and after digest of the twelve affected content tables was
  `ec6ab6b0522e5f3389525320a1cd854f00afa8e59c18fa4a662fe3e131fd0408`.
  Empty control schema is retained. The database plan revision was
  `2bc28cbc2cad1e68ef65b9a41c69343ab6b498cf979c3b5cf34cd3f906744a3c`.
- [Guide and website checks](wiki.md) are separate from gameplay checks.

## Still open

No installed or loaded gameplay claim. Complete the [manual checklist](README.md)
including faction, charm-free access, spell/proc balance, click charges, native
cursor returns, world broadcast, simultaneous claim attempts, item cache
visibility and suffix selection. No deployment or publication was performed.
