# AI-native pilot worksheet

Use one sheet for each observable behavior. Complete the first two sections before implementation. This is a workshop template. It is separate from the machine-readable Nightcap register.

## 1 · What is the user asking for?

- User and job to be done —
- Current failure and smallest reproducible example —
- Stable requirement ID and named owner —
- Given / when / then —
- Negative control and expected result —
- Out of scope and protected state —
- What still needs a human decision —

## 2 · What starts each step?

| Trigger | Who decides or runs it | Input and allowed tools | Expected output | What stops it |
|---|---|---|---|---|
| Request arrives | | | | |
| A missing fact changes the design | | | | |
| Spec and negative control are ready | | | | |
| Implementation changes | | | | |
| Evidence is ready for independent review | | | | |
| Candidate is ready for the user | | | | |
| User reports a failure or signs off | | | | |

For every tool record the provider, whether it is built in, imported or customized, where the instructions live, and what the tool is authorized to read or change. For MCP, identify the client, server, tool name, arguments, data source, freshness guarantee and error behavior.

## 3 · What does the evidence actually establish?

- Tests or commands run, fixture path and controls —
- Source revision, target and relevant runtime identities —
- Dated result and link to the raw evidence —
- Expected and observed failures under deliberate input drift —
- Independent reviewer, primary evidence and verdict —
- Narrowest missing retest —
- User test setup, action and expected behavior —
- Observed build, date, outcome and reproduction —
- Release decision, decision maker and rollback plan —
- Documentation, skill and wiki changes required —

## 4 · What will the team learn?

Record the baseline before trying the pilot. Compare time to reproduce a claim, number of stale results caught before handoff and age of unresolved user checks. Review a missed defect as well as a success. Keep only the practices that make the next decision clearer.
