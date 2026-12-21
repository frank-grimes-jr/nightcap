# Team adoption and metrics

Read this reference when the user asks to roll the workflow out across a repository or organization, automate lifecycle gates, add agent evals, or assess whether the process is working.

## Adoption sequence

Start with the smallest bottleneck and preserve existing control objectives:

1. Choose one stage where handoff or review latency is visible.
2. Name one source of truth for each artifact and link all copies to it.
3. Encode stable repository context in `AGENTS.md` and broadly reusable policies in focused skills with named owners.
4. Give the implementation loop fast local checks before adding autonomy.
5. Add deterministic controls for policies that must always hold.
6. Add consistent review passes and retain human approval for consequential decisions.
7. Automate read-only judgment steps before write steps, and write steps before production actions.
8. Add production feedback only after review, rollback, and permission boundaries are proven.

Do not copy another organization's permissions, hook configuration, or autonomy tier verbatim. Tailor controls to repository sensitivity, existing systems, and the user's authorization model.

## Deterministic controls

Use deterministic mechanisms for invariants such as:

- protected or generated paths;
- formatter, lint, type, schema, and secret checks;
- required test suites and immutable regression tests during a fix;
- branch protection and code-owner approval;
- environment-scoped credentials and network access;
- release authorization and tested rollback commands.

Controls should be fast and local during editing; heavier checks belong at commit, pull request, release, or scheduled-eval boundaries.

## Agent configuration evals

Treat changes to skills, repository guidance, hooks, prompts, and model configuration as behavior changes:

- build eval cases from real accepted tasks and incidents;
- define objective checks for acceptable outcomes;
- run the suite on configuration changes and at an appropriate cadence;
- require review when pass rate regresses;
- add a durable eval after each material production escape;
- retire or refresh cases that no longer distinguish useful behavior.

## Measurement

Measure speed together with quality. Useful pairs include:

| Stage | Leading signal | Outcome signal |
|---|---|---|
| Plan | Time from idea to accepted intent | Intent changes after build starts |
| Design | Time from intent to buildable spec | Requirements rework during implementation |
| Build | First-pass implementation rate | Rework cycles and plan/diff divergence |
| Test | First-pass CI success | Escaped regressions and change failure rate |
| Review | Time to first substantive review | Defects caught before merge vs. production |
| Deploy | Automated triage rate and gate wait time | DORA measures and gate violations |
| Maintain | Time from breach to actionable intent | Repeat incidents and accepted-finding rate |

Do not optimize output volume or concurrent agent count in isolation. Increase autonomy or parallelism only while review quality, rework, and operational outcomes remain healthy.
