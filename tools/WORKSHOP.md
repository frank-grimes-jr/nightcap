# Verify the workshop

Use Python 3.11+, Node.js, Playwright and local Chrome. The scripts take their inputs from the repository root. They do not publish anything.

~~~sh
node tools/check-workshop.cjs --render
python -B tools/package-workshop.py
~~~

The first script checks the explorer, journey, responsive controls and all flow drill-downs. With `--render` it also regenerates the journey poster and end-to-end map as PNG and one-page PDF. Review both page layouts before committing. The second script checks the local links, the journey structure and the contents of the offline archive, then rebuilds the ZIP. Use `--check` to compare an existing archive instead.

The journey starts at `docs/index.html`. Keep `journey.html` as an alias and forward existing `#view=section,step` bookmarks to `explorer.html`. The landing page links directly to the flow map, three filtered catalog views and the QA pipeline. Check these links again on the published site by setting `WORKSHOP_URL` to the site root with a trailing slash and running `node tools/check-workshop.cjs` without `--render`.

The feature walkthrough lives in `docs/case.html`. Use `--case-pdf` to rebuild just the swimlane PNG, one-page map and nine-page handout from local HTML with public links, or `--render` for all diagrams and the handout. Preserve its stable chapter links when editing, distinguish evidence from teaching examples and check the release decision and the print layout. Review the release record separately from player observations.

The walkthrough loads `docs/swimlanes-data.js` and draws six lanes with `docs/swimlanes.js` and `docs/swimlanes.css`. Keep event IDs stable for the `#swim-` links. Review the order, feedback arrows and status of each human decision against the evidence. The tests open every event and check chapter links, narrow layouts and keyboard activation. Inspect both PDFs. The map belongs on the first page and each chapter gets its own page.

The continuous presentation starts at `case.html#tour`. The section links `#tour-flow` and `#tour-case` keep the same counter and session. `docs/story.js` combines the six stages in `journey-data.js` with `journey-art.js`, the vector drawing in `flow-map.js` and the case in `swimlanes-data.js`. Edit the shared sources when the workshop changes. The map contains three decision nodes, ten numbered actions and eight evidence groups in that order. Keep each return instruction next to its decision. Check the highlighted step, its evidence and both paths through each decision.

The browser checks cross both transitions in both directions, reload bookmarked slides, follow QA returns and check phone and projector layouts. Confirm the slide numbers in `docs/staff-workshop.md` when adding steps. Rebuild the ZIP after changing any workshop resource. Extract it and present from `index.html` with networking disabled.

Walkthrough-only presentation mode runs locally from `case.html#present`. Keep the presentation order in `swimlanes-data.js` separate from the drawing order. Each event appears once, after its inputs. A failed check precedes its corrective action. Preserve the difference between parallel assignments and dependencies. Check both full-map and focused views, discussion prompts, saved event links, keyboard controls and return to the selected event. Include `present.js` and `present.css` in offline and print test fixtures.

The journey data file assigns JSON to `window.journey` so the downloaded site works without a server. Each stage has an example, a decision boundary, a source and a section link. Milestone rows contain a date or sequence, title, description, zero-based stage number and source. Each breakthrough row has a short label, headline, old behavior, discovery, new control, source caption and URL.

Treat the guide and source snapshots as dated material. Keep worksheet copies in docs and the lifecycle skill identical. Update public references and their reviewed fingerprints when a skill or reviewer changes.
