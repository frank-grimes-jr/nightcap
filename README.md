# Nightcap engineering

**[Present the full story](https://frank-grimes-jr.github.io/nightcap/case.html#tour)** · 56 slides from the engineering journey through the end-to-end flow, feature handoffs and team discussion. Use the arrow keys to advance or go back. Press **R** to jump to a QA stop.

**[Engineering evolves. So should your AI-DLC.](https://frank-grimes-jr.github.io/nightcap/)** · [End-to-end flow](https://frank-grimes-jr.github.io/nightcap/flow.html) · [Journey poster](docs/journey.pdf)

Follow the Nightcap project from early manual work to skills, MCP lookups, a coordinator and independent specialists. Git evidence and owner recollection are labeled separately.

**[Feature walkthrough · Prismatic Dragonstones](https://frank-grimes-jr.github.io/nightcap/case.html)** · [Present walkthrough only](https://frank-grimes-jr.github.io/nightcap/case.html#present) · [Interactive swimlanes](https://frank-grimes-jr.github.io/nightcap/case.html#swimlanes) · [One-page map](docs/swimlanes.pdf) · [Map and eight steps](docs/case.pdf)

Follow the original crafting question through agent assignments, balance tests, a rollback and the release. Player acceptance is tracked separately.

[Reevaluate the workflow](docs/review.md) after a consequential discovery. [Maintenance instructions](AGENTS.md) explain how to record and verify a change.

[Open the interactive explorer](https://frank-grimes-jr.github.io/nightcap/explorer.html) · [Download the workshop](https://frank-grimes-jr.github.io/nightcap/workshop.zip) · [PDF guide](docs/guide.pdf) · [Game source](https://github.com/frank-grimes-jr/nightcap/tree/main)

This dedicated branch publishes the engineering workshop and reusable project tools. Start with the six development stages. Open **MCP lookups** to inspect eight recorded calls, **Evidence** for the nine pilot criteria, or **Staff workshop** for the five exercises. The [facilitator guide](docs/staff-workshop.md) takes about 30 minutes.

![Spec-driven development pipeline](docs/development-pipeline.png)

## Explore the implementation

| Resource | What is included |
|---|---|
| [Skills](skills/) | Project routing, development, Kunark QA, operations, worldbuilding, texture research and the AI-native SDLC |
| [Plugins](plugins/) | Read-only EQEmu MCP server, routing skill, cache policy and tests |
| [Agents](agents/) | Six Kunark roles, three independent QA reviewers, worldbuilding and Blender profiles |
| [Evidence](evidence/) | Requirements, review decisions and test receipts for the engineering pilot |
| [QA tooling](tools/nightcap_qa/) | Evidence checker and tests for the corresponding source tree |
| [Study](study/) | Archived six-dragon trial inputs and verification code |
| [General workshop](https://github.com/frank-grimes-jr/ai-native-sdlc) | Shared skills, external package notices and a project-neutral lab |

## Reproduce the archived study

Use Python 3.11 or newer from a Git clone of this branch. No game, realm or database is required.

~~~sh
git clone --branch engineering --single-branch https://github.com/frank-grimes-jr/nightcap.git
cd nightcap
python -B skills/nightcap-development/scripts/context.py --root . --check
python -B skills/nightcap-kunark-qa/scripts/run.py verify --plans study/step-plans.csv --trials study/step-trials.csv
~~~

The study contains 47 plans and 1,410 saved outcomes. Recounting trials does not rerun combat. See [the QA diagram](docs/qa-pipeline.png) and [plugin guide](plugins/README.md) for additional checks.

## Scope and publication

The explorer preserves a dated engineering example. Five of eight independent reviews passed their limited claims. Three lacked a control. Seven normal-player checks remained open. Treat the user form as practice only and keep real observations private. Menu labels in the historical catalog describe the original working environment. This branch supplies public editions of team skills and profiles. Private runbooks, player exports, credentials, machine paths, game assets and the native execution environment are excluded.

Pages serves only the docs folder of the engineering branch. The public workshop is separate from the player site, gameplay branches, wiki and live services. The [publication record](CHANGES.md) describes the first release and how to verify it.
