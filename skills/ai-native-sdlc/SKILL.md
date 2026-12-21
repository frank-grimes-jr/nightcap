---
name: ai-native-sdlc
description: "Run non-trivial coding changes through an AI-native software lifecycle: clarify intent, design and plan against the codebase, implement incrementally, verify continuously, review independently, and feed operational learning back into the next change. Use for features, behavior-changing bug fixes, refactors, migrations, CI/deploy work, and production follow-ups; skip for explanations and tiny mechanical edits."
---

# AI-Native SDLC

Use a traceable loop of accepted inputs, small changes, objective checks, and human judgment. The goal is faster feedback with preserved control, not paperwork.

This workflow adapts [Anthropic's AI-Native SDLC playbook](https://claude.com/blog/the-ai-native-sdlc-playbook) to Codex conventions and authorization boundaries.

## Calibrate the workflow

Match rigor to uncertainty and blast radius:

- **Routine:** Treat the user's request as accepted intent. Keep the plan in the task, implement the smallest coherent change, run focused checks, and review the diff. Do not create lifecycle documents just to satisfy the workflow.
- **Non-trivial:** Make intent, acceptance criteria, constraints, affected systems, a file-level plan, risks, and proof explicit. Use the repository's existing issue/spec/ADR locations; create markdown artifacts only when they improve handoff or auditability.
- **High-risk or production-facing:** Require explicit artifacts, deterministic policy checks, independent review, a human approval boundary, rollout and rollback evidence, and a monitoring or regression plan.

If the repository or an external tracker already owns an artifact, treat it as the source of truth and link or update it rather than silently creating a competing record.

## Run the loop

### 1. Plan: capture intent

- Identify the problem, desired outcome, affected users and systems, constraints, exclusions, open questions, and measurable success.
- Inspect primary evidence such as the user's request, issue, failing behavior, logs, or incident record.
- Surface only uncertainties that materially change the implementation. Use safe, explicit assumptions for the rest.
- For a substantial or reusable handoff, use the `intent.md` template in [references/artifact-guide.md](references/artifact-guide.md).

The output is an accepted intent, not a premature solution.

### 2. Design: turn intent into a buildable specification

- Read the accepted intent and inspect the actual codebase, interfaces, data flows, repository instructions, and relevant policies.
- Define functional behavior, non-functional constraints, interfaces, data or migration effects, failure modes, observability, and acceptance criteria.
- Flag contradictions, unresolved policy decisions, and assumptions with material risk. Do not bury them in implementation detail.
- Record significant decisions in the repository's established spec or ADR format. Use the `spec.md` template only when no suitable convention exists.

The output must be precise enough that an engineer who missed the discussion can judge the implementation.

### 3. Build: plan first, then implement in small slices

- Before editing, name the files or components likely to change, the order of work, the riskiest step, alternatives rejected, and the checks that will prove each slice.
- Prefer thin, reversible slices. Keep unrelated files and refactors out of scope.
- Read repository guidance such as `AGENTS.md`; keep repo-specific commands, architecture, and recurring mistakes there. Put broadly reusable policy in a skill.
- Keep the plan synchronized when implementation materially departs from it.
- Parallelize only work with genuinely independent ownership or files, only when the user or governing instructions authorize delegation, and only while review capacity keeps pace.

### 4. Test: keep a continuous feedback loop

- Give every change an objective check: tests, build, lint/typecheck, contract checks, runtime behavior, or a visual comparison.
- For a bug fix, reproduce the defect with a failing test first when feasible; confirm it fails for the expected reason, then fix the implementation without weakening the proof.
- For UI work, inspect the rendered result and iterate on observable discrepancies.
- Run focused checks during implementation and the proportionate final suite before reporting completion.
- Report exact evidence and distinguish passed, failed, skipped, and unavailable checks. Never claim success from inspection alone.

If a policy must never be violated, recommend or use a deterministic control such as CI, a formatter, a linter, a protected path, a permission boundary, or an approval gate. Skill instructions are advisory, not enforcement.

### 5. Review and deploy: separate findings from approval

- Review the final diff against intent, spec, plan, and repository policy.
- Use distinct passes for correctness/regressions, security/privacy, and compliance with the accepted design. Rank findings by impact; keep style notes subordinate to behavior and risk.
- Use independent review when risk warrants it. The authoring agent may address findings but must not represent itself as the human approver.
- Let automation proceed only to the authorized boundary. Never infer permission to commit, push, merge, release, deploy, access production, or bypass a gate.
- For deployment work, require a tested rollback path, environment-scoped permissions, and evidence that the relevant gate was satisfied.

### 6. Maintain: turn operations into the next intent

- Prefer deterministic detection for alerts and control bands; use the agent for diagnosis and proposal after a threshold is crossed.
- Start read-only. Route changes through the normal review and approval path; use only pre-authorized runbooks for operational actions.
- Convert material incidents, recurring review findings, and repeated agent mistakes into durable feedback: a regression test or eval, updated repository guidance, a policy skill update, or a new intent.
- Record what was observed, the evidence, the decision, the owner, and the follow-up check.

## Reevaluate the AI-DLC

When development reveals a repeatable improvement, a false pass, a repeated correction, a costly handoff or a new dependency, reassess the workflow as part of that change. Use [the review worksheet](references/workflow-review.md). Decide whether to keep the current approach, add capability, simplify it or retire a step.

Start with a direct solution. Capture repeated judgment as a skill. Add a tested operation for repeated retrieval and package it with routing instructions when reuse justifies a plugin. Use one specialist for bounded judgment, a coordinator for shared dependencies and a small fleet only for independently verifiable questions. Preserve human ownership of release decisions.

Compare old and new behavior against the same case and negative control. Record the evidence, limits, decision and next review trigger. Update the affected workflow, tests, skills and public-safe journey example when warranted. Changes to publication or external systems require their own authority.

## Completion gate

Before calling the task complete, confirm:

1. The delivered behavior matches the accepted intent and acceptance criteria.
2. The implementation and lifecycle artifacts agree, or departures are documented.
3. Proportionate verification ran and its evidence is reported.
4. The final diff was reviewed for regressions, security/privacy, and scope.
5. Any required human decision or external action remains clearly identified and unclaimed.
6. New operational learning was captured where it will prevent recurrence.

For reusable artifact shapes, read [references/artifact-guide.md](references/artifact-guide.md). For team-wide rollout, automated gates, evals, or metrics, read [references/adoption-and-metrics.md](references/adoption-and-metrics.md).
