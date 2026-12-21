# 0090. Award Ascended finished cultural armor on success

Accepted for the December 21, 2026 release. The owner requested the prepared
cultural armor change, testing, QA, main integration and OVH deployment.

Use the [reviewed catalog](../items/cultural-armor-catalog.json) from 0a2c18b00.
Change only the pure armor reward entry in each listed recipe. General recipes
share cultural containers. Inferring membership from the forge, item name or
race would also upgrade unrelated combines. A global summon hook would affect
other sources and existing quest behavior.

The direct reward removes three upgrade steps for these pieces. The recipe,
materials, failure risk, skill and wear conditions still determine access.
Both smithing and tailoring use current Ascended definitions. No weapon retune,
new recipes, inventory conversion or new item stats. Recheck the explicit list
and dependencies before adding any recipe. Balance and player acceptance
remain separate from release verification.

See the [runbook and QA](../releases/cultural-armor-20261221/README.md).
