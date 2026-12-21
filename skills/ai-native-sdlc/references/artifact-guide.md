# Artifact guide

Use these shapes only when an artifact improves clarity, handoff, traceability, or governance. Prefer an existing issue, spec, ADR, pull request, or incident system when it is already authoritative.

## Intent

```markdown
# Intent: <outcome>

## Problem and evidence
<What is wrong or missing, and what proves it?>

## Desired outcome
<Observable result, not an implementation prescription.>

## Affected users and systems
<People, services, interfaces, data, or workflows.>

## Constraints and exclusions
<Security, compatibility, timing, policy, and explicit non-goals.>

## Success measures
<Quantifiable behavior or acceptance criteria.>

## Open questions and assumptions
<Only material uncertainty; name an owner where one exists.>
```

## Specification

```markdown
# Specification: <change>

## Context
<Accepted intent and current-system evidence.>

## Behavior and user experience
<Required flows, edge cases, and failures.>

## Technical design
<Components, interfaces, data flow, state, and compatibility.>

## Safety and operations
<Security/privacy, observability, migration, rollout, and rollback.>

## Acceptance criteria
- <Objective criterion and how it will be checked>

## Decisions, concerns, and unresolved items
<Tradeoffs, contradictions, assumptions, and required owners.>
```

## Implementation plan

```markdown
# Plan: <change>

## Inputs
<Links or paths to accepted intent/spec/issue.>

## Change map
- `<path or component>`: <purpose>

## Ordered slices
1. <Small coherent change> — proof: <test/check>

## Risks and alternatives
<Riskiest step, blast radius, rejected options, recovery.>

## Final proof
<Focused tests, broader regression checks, runtime or visual evidence.>
```

Update the plan when the implementation changes architecture, scope, risk, or proof. Minor file-name drift does not require ceremony.

## Review record

```markdown
# Review: <change>

## Inputs checked
<Intent/spec/plan and diff or revision.>

## Findings
- [severity] [correctness|security|policy|scope] <finding and evidence>

## Verification evidence
<Commands, results, runtime observations, and omitted checks.>

## Residual risk and human decision
<What remains and who is authorized to accept it.>
```

Keep findings concrete and actionable. Do not inflate style preferences into blockers or repeat issues already enforced deterministically.

## Incident feedback

```markdown
# Operational feedback: <event>

## Observation and evidence
<Symptom, timestamps, metrics/logs, and affected scope.>

## Diagnosis and confidence
<Likely cause, alternatives, and uncertainty.>

## Decision
<Fix now, schedule, dismiss, or invoke a pre-authorized runbook.>

## Loop closure
<New intent/issue, regression test or eval, guidance update, owner, and follow-up check.>
```
