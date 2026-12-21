# Maintaining the AI-DLC journey

This repository publishes from `engineering`, folder `docs`. Use the dedicated engineering history only. Never merge it into gameplay or modify the private player guide, wiki or game runtime as part of publication.

When a discovery changes how work is performed or verified, reassess the AI-DLC before closing that change. Apply [the review worksheet](docs/review.md). Keep routine fixes small. A new role, tool or plugin requires evidence that it solves a recurring problem. Retire redundant complexity when the same controls work with less effort.

## Record a durable change

1. Record the old behavior, discovery, verified outcome and limits. Preserve dated history and distinguish what a source proves from a recollection. Never present an illustration as measured results.
2. Update the relevant skill, tool, reviewer profile or regression. Update `docs/journey-data.js` when the engineering story changes. Preserve the six capabilities as options. Append a sourced milestone in `history` or a worked example in `labs`. Use a concise explanation and link to a verifiable public source. Keep the journey landing page (`docs/index.html`) and the first printable example aligned with the new lesson.
3. If handoffs or decision gates change, update the corresponding explorer and end-to-end flow. Check the relevant acceptance policy, runbook and related print assets. Link each change to a test or a clearly identified manual check.
4. Run the [workshop checks](tools/WORKSHOP.md) from the repository root. Check what users actually see at mobile and desktop widths. Keep the PDF, diagram and offline ZIP in sync. Review the final diff for unintended files and sensitive data.
5. Publish only within current authorization. Compare the Pages source revision and downloaded files against the reviewed outputs before reporting publication. A commit, a deployment and user acceptance are separate events.
