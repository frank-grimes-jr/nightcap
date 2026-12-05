# 0080 · Explicit authored Classic stock progression

Date: December 4, 2026. Gameplay validation and deployment status are recorded in
`docs/balance/classic-20261204/release-status.json`.

Classic stock equipment often lacks useful healing, spell and resource stats.
Changing the historical tier formula globally would also alter later expansions
and could amplify already strong melee skills. Regenerating tiers from improved
Normal items would compound the same adjustment.

Use an explicit, reviewed catalog of verified Classic stock families. Pin the
historical Normal and quality vectors, then apply bounded role-based HP, mana,
Heal Amount, Spell Damage and heroic STR targets. Newly authored values are
multiples of five. Preserve stronger values, custom definitions, occupied effects,
sockets, weapon ratios and restrictions. Full-row migration and byte-level cache
guards authenticate the exact runtime transition.

Keep historical tier calculations as provenance. Current generation applies the
authored overlay last and accepts complete old or approved vectors; arbitrary
mixed/custom drift fails closed. Do not feed improved Normal values back into
tier math. Unlisted later-era families are untouched; earned Classic items retain
their authored targets when expansion availability advances.

Measured heroic STR floors of 5/5/10/10 were selected over larger increases.
Light Healing receives a 125% item Heal Amount floor while Greater Healing keeps
its formula. Confirmed held-class Kick/Frenzy defects are corrected independently
of damage multipliers. No blanket melee-skill or proc multiplier is introduced.

Native progression and encounter comparisons retain deaths and timeouts. They
support bounded improvement, not universal solo viability or build parity. More
aggressive global floors, custom encounter changes and AA rank changes are outside
this decision. Player acceptance remains a separate gate/evidence category.
