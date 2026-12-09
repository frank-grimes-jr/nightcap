# Personal-era release status — December 9, 2026

Implementation is merged to dev via PR585 (`418d34fc5c440f190a34f11123265f2b02ac4843`) and test via PR586 (`0505d7011154be3326a8cdaee940331c4897d75f`). The 19 personal-era integration tests pass after preserving the dungeon-appearance integration; 17 operator tests and earlier native/SQL reviews also pass. Exact owner QA is in README.md and PR586.

No progression runtime installation, main/production promotion, or public wiki publication is claimed. The sealed Yael-based LocalDev candidate has manifest `63a99aa6f84b0e454b2cdd237372475924ffbd53515e46cdd7b2e284467add8f` and zone `83c4e27c8ca71ece42a96cd589e4c1a5183fb196edd08445c6442fc57cde1797`.

The first prepare attempt refused the shared release lock before mutation. On December 9, a fresh prepare passed that lock but failed baseline verification with `Configured image reference drift`. No prepared, activation, held or deployed receipt was created for progression. Do not bypass that comparison or reuse the old binary against a changed dungeon contract/cache. Establish the active release's completed independent verification first, then capture its exact baseline and produce a reviewed compatible successor. Another release's incomplete activation must not be replayed or recovered as part of this feature.

The quest controls personal zones, level cap, normal spells and curated AAs under the global release ceiling. Only Classic is release-ready. Current custom content and Classic permissions are preserved; later expansion manifests, AA refresh behavior and further credentials still require review.

Read-only December9 observation: LocalDev selected dungeon-appearance image `e338c55d3ef43213ec7b5c58132ab8117e6d61b058f2c0fa73a82f48c95260aa`, zone `7539b914d16d945f99166313d5f51e9284103214e0fb4a3d853e4fce9f923eab`. Its stage contains activation, backup, SQL-applied and image-selected evidence but no final independent verification receipt at this observation. This is a deployment prerequisite, not proof that the appearance release failed. Progression did not change this runtime.
