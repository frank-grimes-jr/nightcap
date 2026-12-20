# 0089. Award Type 7 gems once at corpse creation

December 20, 2026. Proposed for testing.

Classic and Kunark need drops before endgame and outside armor. Reusing
existing loot tables risks spillover from shared tables and duplicate awards
under the global multiplier. A crafting-only route would preserve control of
supply but would leave ordinary leveling kills unchanged.

Use one independent roll after existing scripted cleanup. Group the 21
positions by accessory, armor and held item. Weight them 48/32/20 to favor
underserved slots while keeping held drops useful on fewer compatible hosts.
Use enemy level and expansion for the band. The existing quality roll, training
and Reforging Box govern progression. No new socket or global rule.

The new drops require a matched item cache and binary. They are absent from
static loot table queries, so the [guide and QA plan](../items/type7-drops/README.md)
describe the rates separately. Measure saturation and combined combat power
before promotion.
