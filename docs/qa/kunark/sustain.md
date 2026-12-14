# Kunark raid sustain · December 14, 2026

Private QA only, following [combat](combat.md). No new items, database writes to gameplay definitions, client patch, public wiki change or shared release. A public release would need a gear guide and raid notes explaining these conditional bonuses. Item inspection does not show them.

## Rules

Server-side zone overlay in server-mods/code. Pair common/kunark_sustain.h with zone/client_mods.cpp, zone/spells.cpp and zone/effects.cpp. Require global and personal era 1, level 51–60, zone version zero, active aggro and membership on a reviewed boss hate list in its original zone. The 16 bosses are the six original Peak dragons, Gorenaire, Trakanon, Talendor, Severilous, Faydedar, Venril Sathir, the three Chardok royals and Drusella. Other opponents alone do not qualify. While engaged, the bonus follows the character, including while targeting an add or self.

Each worn Polished, Exalted or Ascended piece from the 122 reviewed stock families in combat.csv counts once, up to five slots from charm through waist. No Normal items, augments, inventory, custom items or epic copies. Tier bonuses do not multiply.

* Add three mana per piece per combat tick before the existing level-based ceiling and multiplier. No change to rest, baseline item regeneration or its cap. The test Wizard's first Hoshkar tick rose from 15 to 30.
* Add two percentage points per piece to the existing attacked gem-cast check, limited to 95% without reducing higher chances. Apply before movement penalties and only to allowed spells. No guaranteed casts or changes to stuns, click effects, AA casts or procs.
* Reduce Defensive 4499 or Evasive 4503 reuse by ten seconds per piece at activation. Use the stronger of this and existing focus. Preserve shared timer 1, class checks and base spell definitions. Five pieces yielded 580 and 418 seconds. Fortitude remained 2400 seconds on timer 2 and Warlord’s Tenacity remained 3600 seconds. Gear can be changed after activation without rewriting a running timer.

Hastened Mend 4801–4803 is already in the legal pool. All three ranks purchased for 18 AA reduced 360 seconds to 270. Hastened Mending 483 targets AA families 58 and 418, not skill 32. Hastened Defensive Poses 10653 targets other disciplines. Hastened Fortitude 6611 and Hastened Warlord’s Tenacity 14040 are outside the current allowlist. No AA gates or ranks changed.

## Measurements

[Paired medians and counts](sustain-results.csv) cover six Peak dragons, three seeds each, 600 seconds, level 60, 200 AA. Warrior / Cleric plus Monk or Wizard. Peak gear, native client and NPC logic with synthetic transport, single opponent. Before and after each have 414 trials, including 72 duplicate controls verified on duration, outcome, mana and remaining boss HP. Repeated controls are excluded from the summary. Diagnostic temporary filenames collided on the first parallel attempt. Affected controls were rerun with separate paths and validated against fixture IDs.

Packet is the instrumented control (Superior Healing below 55%, Tenacity below 80%). Early heals below 70%. Resource adds Mend below 75% or a Wizard reserve of 1500 before nuking. Both combines early and resource. Later shifts Tenacity to 45%. Def and evade open the named discipline, retry when available and request Fortitude below 40% if free. Suffix 70 means early healing. Save70 adds the reserve to evade70. Low means fewer than 185 mana at death. Stun counts a stun in the final five seconds. Categories can overlap.

* Monk control wins/deaths/timeouts 3/7/8 → 3/4/11. Evasive deaths 4 → 2 with no wins. An additional 18 Hastened Mend trials yielded 3/4/11, reallocating 18 points from innate charisma and fire protection, so this is not an isolated Mend effect.
* Wizard control median time 114.8 → 102.5 seconds. Save70 337.2 → 373.1 seconds, still 18 deaths including 16 low on mana. Lure interruptions 72/288 → 44/282 in control. Superior Healing interruptions across both controls 41/1042 → 42/1042. Only Silverwing fell. No conclusion of general healing improvement or full-zone readiness.
* Classic gear and synthetic missing-credit controls matched the old binary on traces, ledgers, activation attempts, duration and outcome. One piece yielded 620 seconds on Defensive. No boss or spell edits.

## Verification and recovery

Run python docs/qa/kunark/check_sustain.py artifacts/realm/balance and compile tools/tests/fixtures/kunark_sustain.cpp with C++17 and server-mods/code as include root. Input evidence lives in artifacts/realm/balance/sustain and tuned. The latter contains native.tar.gz (438 input/output pairs including six boundary checks), tuned.csv and Kunark-sustain.html. The scripts and synthetic transports are diagnostic only.

Rebuild zone against the paired private source. Before replacing the private binary verify internal network, empty sessions, synthetic accounts and the expected previous hash. Stop the private supervisor gracefully, install zone and restart it to load. Private zone 3c2ccd09408c replaced cab3b467708a, backed up in the game container at /tmp/pre-sustain-1214-zone. Reverse with the saved zone under the same stop and restart procedure. Item and spell cache hashes unchanged. No shared deployment.

Manual QA remains open. Check pre-pull and post-pull recovery with zero, one and five pieces at Venril Sathir in Karnor and Silverwing in Peak. Confirm the shared discipline timer and Mend AA, then test Phara Dar stuns and sustained Wizard healing under player control. Recheck after leaving combat and after zoning.

Private health and saved Virella login to veeshan and camp verified. LocalDev and production remained expansion 0 with both caps 50. Private QA remained expansion 1 with both caps 60.
