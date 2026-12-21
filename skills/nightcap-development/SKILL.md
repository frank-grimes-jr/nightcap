---
name: nightcap-development
description: Route Nightcap EQEmu design, implementation and QA to the correct source, read-only lookups and evidence. Public engineering edition with no production access.
---

# Nightcap development

Nightcap favors solo play with demanding preparation, resource management and earned progression. A quality-of-life improvement still needs a balance check. Review class combinations, legal AA ranks, gear, augments, buffs, pets and sustain together.

## Start with the task

Read the selected source checkout’s AGENTS.md, branch, local changes and dated release records. Use [operations](references/operations.md) for build and reload reasoning, [system routing](references/systems.md) for the affected code and [engineering QA](references/engineering-qa.md) for evidence. Treat the THJ comparison as historical. Do not infer the running build from a local checkout.

Prefer the nightcap-eqemu plugin when available. Select the target explicitly and start with a compact result. A missing profile means unavailable. Check local source and the release receipt separately. Use only the source and evidence needed for this task.

## Revisit the workflow when development changes it

Use the [AI-DLC review](../ai-native-sdlc/references/workflow-review.md) when a new control, repeated failure, tool or handoff changes how we develop. Keep the engineering [journey](../../docs/journey.html) and affected flow diagrams current, including any simpler path that now suffices. Check source evidence, distinguish operator recollection from dated records, preserve privacy and verify authorized publication separately.

## Build and verify

1. Express one observable requirement, its expected outcome, a negative control, protected state and owner. Record build and client assumptions.
2. Implement the smallest reversible change. Run focused checks, then integration checks. For a data change, use a disposable copy with repeat and recovery controls.
3. Ask the matching read-only reviewer to inspect the raw evidence before reading the author’s verdict. Mark absent controls unverified. For Kunark, use the controlled study skill and keep unsupported builds separate.
4. Document the test build, zone, NPC, setup, action, expected result and failure path for normal-account play. Preserve the owner decision independently. No source file, profile or skill authorizes deployment.
5. Update CHANGES, relevant status and runbooks, reviewed reference fingerprints and wiki impact. Keep source, test, runtime, guide publication and player acceptance separate. Reproduce verified defects in tests.

Run `python -B skills/nightcap-development/scripts/context.py --root . --check` from this engineering branch to compare the reviewed public files. Use the matching source checkout when evaluating actual game behavior.
