# Official Nightcap Wiki

Target: `https://wiki.nightcapgame.org/`. Publication state and host setup are in
[the runbook](../docs/ops/nightcap-wiki.md). The private player guide remains a
separate site. A public wiki does not grant accounts or game access.

## Build and check

Run from this `wiki/` directory; Python 3.10+ and Node are sufficient. No packages,
database, server APIs or account system are needed.

```powershell
python -B -m unittest -v test_wiki test_deploy test_update test_refresh
node test_search.cjs
node test_equipment.cjs
node test_experience.cjs
node test_build_lab.cjs
python -B -m unittest test_build_lab
python -B build.py --package ABSOLUTE_NEW_FILENAME.tar.gz
python -B -m http.server 8767 --bind 127.0.0.1 --directory dist
```

Open `http://127.0.0.1:8767/`. Search requires JavaScript; all articles, directories,
contents and links are static HTML and remain readable without it. The Linux-only
recovery test is deliberately skipped on Windows and must run on the host before
deployment. Packaging emits an exact SHA256 manifest alongside the immutable tar.

## System guides and the game catalog

Run `python -B build.py`, then `node test_library.cjs` and
`python -B -m unittest test_library`. Create a new private service directory
with `python -B library_bundle.py ABSOLUTE_NEW_DIRECTORY`. For data previews
and the installed service see the [operator guide](../docs/ops/wiki-library.md).
Use `node test_library_browser.cjs` for a loopback preview. For an authorized
release check, `node test_library_browser.cjs --production` reads the official
HTTPS site. Both modes require Chrome and Playwright. The fallback test
blocks one request inside the test browser only.

Edit the owning article first. `systems.py` composes focused guides from
its headings, builds the systems directory and indexes deep links, including
the comparison rows. Keep the question links on Start here and the global
tabs in sync. `assets/library.js` supplies both search interfaces. The
builder bundles it and `assets/library.css` through the existing routes.
Keep identifiers, fits and bonuses in their reward generators. The static
site alone supports guides, search by section and reward comparisons.
Full database search also needs the single public projection.

### Writing a system introduction

Give each focused guide a plain definition in `systems.START`. Each entry
names a row in `changes/topics.json`. Use that row for the original EQ rule
and the corresponding Nightcap rule. The rest of each guide comes from
the owning article. Keep all old section IDs, including IDs moved into a
disclosure. Make the first action visible above the long tables.

The Cultural armor walkthrough in `cultural_guide.py` builds from six
reviewed waist recipes in `cultural-examples.json`. Check them against a
current public library projection with `python -B cultural_guide.py INDEX.json`.
Review the item, skill gates, quantities, stations, returned tools and
tips before regenerating with `--write`. The checker also compares the
complete set of graded outputs and their minimum levels. Keep the small
selection in Git. Keep the full capture and private reader outside the site.

`assets/cultural.js` selects an example with `#recipe-27826` or opens the
recipe browser directly with `#craft-27826`. The latter reuses the item
page's `assets/crafting.js` for subcombines, sources, totals and socket fits.
The browser downloads the public index on demand. Older catalogs offer
only the ingredient links. The six walkthroughs work without a download.
`assets/guides.css` is bundled with the rest of the site.

After building, run `python -B -m unittest test_system_guides test_library`,
`node test_crafting.cjs INDEX.json` with the enhanced public projection and
`node test_system_guides_browser.cjs http://127.0.0.1:8795/` with that
projection served at `/library-data/index.json` on the preview. Run the
existing library browser checks too. See the [reader operations and player
checks](../docs/ops/wiki-library.md#guides-and-crafting-in-production).

### Maintaining refreshed craft data

The installed reader owns the complete recipe, merchant, material, spawn,
ornament and augment compatibility projection. Bundle it from the same
guide checkout. The seed includes the IDs of 500 published rewards.
The capture rereads their type, slot, class and restriction fields on every
run. Keep the public family names, sources and tier descriptions in their
reviewed guide generators. Changes to the set of published reward IDs
require seed review and a reader upgrade. The timer fires at 05, 20, 35
and 50 minutes past every UTC hour. Release checks and recovery are in
[the library runbook](../docs/ops/wiki-library.md).

Run `node test_library_refresh_browser.cjs http://127.0.0.1:8796/`
against the new projection on loopback. It changes fixtures inside one
browser to verify refresh of quantities, sources and augments without a
page reload. Also run `python -B ../tools/tests/test_build_lab_heals.py`
on the Windows build machine. The [Build Lab review](../docs/build-lab/README.md)
explains the dated controls and current casts.

## Simple player wiki

The November 13 redesign uses a Project 1999-style reading layout: a narrow
sidebar, article tabs, white pages, blue links, compact tables and plain topic
lists. Home provides four static topic groups. It needs no JavaScript for
navigation. Search, saved pages, equipment filters, Loot finder and Build Lab
remain available. The builder bundles `assets/simple.css` and
`assets/library.css` into the existing versioned CSS route.

Use ASD-STE100 Issue 9 as the writing standard. See `STYLE.md` for sentence
limits, terminology and instructions. Keep operational evidence, source review,
release readiness, validation and testing status in private records. Public
pages have no readiness labels, review dates or testing notices. This is an
editorial rule; it does not change gameplay deployment or approval requirements.

Features lists custom systems with short links to the owning guide. Guides own
instructions and restrictions. Change Log contains short dated updates. Keep
old article URLs and fragment IDs, including bookmarks into replaced notices.
The old `unreleased.html` URL now provides a guide directory.

## Maintain content

- Edit `articles/*.json`: title, summary, category, body (reviewed HTML), release
  status, review date, source references, and optional search keywords.
- `catalog.json` is an explicit public projection of the October 9 released item
  data. It contains only enabled zones and published item stats. `catalog.py`
  generates zone/item articles and their indexes. Update the projection from a
  verified release; never publish raw database exports or operational documents.
- Article source ledgers remain private and are omitted from built HTML/search.
  `content-review.json` records the latest reviewed source revision and supplemental
  deployment evidence. Do not use the older wiki branch's gameplay files as live
  authority. The October23 paired release gives two passive AA per level and level-1 percentage controls;
  review the latest operations evidence before changing either claim.
- Keep release status and dated evidence in private source metadata. Do not render
  those fields in HTML, search results or public notices.
- `assets/traders-at-dusk.png` and `moon.svg` are unchanged approved site artwork.
  CSS and browser search are local. No third-party trackers or dependencies.

The coordinated October24 release contains 489 articles plus All articles,
Search, and 404 pages (492 HTML pages and 499 public files). Ashen Compact
adds its campaign guide, Kael page and fourteen exact item pages; High Keep
rescue and pending gameplay acceptance are described in the owning guides.
`items.html` is the Equipment catalog: 96 item families with their four qualities
together, type/slot/level/zone/name filters, sorting and 12-family pagination.
The URL preserves filters; all item links remain in static HTML without JavaScript.
`equipment.py` generates the directory. Its small CSS/JS files are bundled into
the existing public assets by `build.py`, with content-based cache versioning.
Run `test_equipment.cjs` for filtering, paging and all 384 exact variant names.
This is a custom-system and reward wiki; it is not the full ordinary game database.

`catalog.json` also has a separate `chapterhouse` projection for the verified
expedition release: four Ember qualities, three miniboss items, six final Raid
variants and Camil's existing helmet. `chapterhouse_catalog.py` generates its
zone and item pages with distinct acquisition/forging rules. The Classic Hunt
directory stays at 384 variants and 96 families. Whole-site links and the new
reward boundary are checked by `test_wiki`; preserve the existing Build Lab and
automatic loot finder when publishing this release.

## Browser tools

Quick search uses `/` or Ctrl/Command+K. Saved pages use `nightcap.saved` in
browser storage and never a server account. Blocked storage falls back to the
current visit. HTML articles and directories work without JavaScript. Old theme
preferences are ignored; the shared layout is light. Deep links open enclosing
reference disclosures automatically.

Build Lab retains its calculations, import checks and browser-local saves.
Describe its numerical scope and model limits directly, without development
labels. Loot finder retains its separate read-only refresh and production route.
This redesign does not alter catalog values, game rules, client pairing or
hosting configuration.

Run `python -B -m unittest test_wiki test_public_language test_refresh` and the
existing Node tool checks. `test_public_language` checks every built page and
search record for prohibited readiness language and preserves published URLs,
article anchors and numeric catalog inputs against a portable release contract.
Browser review was excluded by the owner for this change; do not claim visual
or interactive browser results.

## Verification contract

### Production loot finder

`loot-finder.html` adds any-held-class search (up to three), optional all-class
matching, the active production era, slot/quality/level/zone/name filters and
per-item mob/location/drop-rate details. `loot_capture.py` uses a fixed content
allowlist in a read-only MariaDB transaction. `loot_model.py` projects public
fields and calculates native database-loot probabilities; `loot_refresh.py`
publishes immutable snapshots. `loot_install.py` guards the initial JSON route
and systemd installation. The owner-approved reader, timer and JSON route were
installed October 22, 2026; publication/refresh evidence is in the release folder.

The release has460HTML pages/467public static files. Dynamic JSON is separate;
the existing Hunt catalog remains384variants/96families. Player rows, credentials,
raw captures, scripts and manifests are excluded from both public surfaces.
Private dungeon, quest, scripted and Hunt acquisition remain separate guides.

From `wiki/`, run `python -B -m unittest test_loot_model test_loot_refresh
test_loot_install`, `node test_loot_finder.cjs`, and the existing complete-site
checks. From repository root, `python -B wiki/verify_loot_linux.py` runs Linux
recovery tests and200,000-roll native comparisons in existing local Docker images,
with network disabled and the checkout mounted read-only. It uses a private
fixture at `artifacts/wiki-loot/content.json.gz`; never commit or upload it.
The script writes its receipt under that ignored directory.

`python -B wiki/verify_loot_nginx.py` checks the compressed-only storage contract
in offline local containers using synthetic data. Public `.json` URLs are served
by static gzip/gunzip; manifests hash decoded bytes and direct `.gz` URLs are
denied. The publisher keeps eight generations and reserves 256 MiB free disk after
staging allocation. Compression changed storage only, not filtering or rate math.

Local preview: `python -B wiki/loot_refresh.py --capture
artifacts/wiki-loot/content.json.gz --output artifacts/wiki-loot/preview`, then
`python -B wiki/preview_loot.py` at loopback port8769. This is a fixed local capture;
the production timer is separate. The UI does not expose an SQL console or DB port.

[ADR](../docs/adr/0068-production-wiki-loot-reader.md),
[operator/recovery](../docs/ops/wiki-loot-reader.md),
[evidence and acceptance](../docs/releases/wiki-loot-finder-20261022/README.md).

### Complete site checks

Python checks all generated local links, fragment targets, assets, unique IDs,
single page titles, catalog families, key live values, release labels, exact
package contents and private-data exclusions. Node exercises the actual browser
search script against the built index. Browser QA covers real navigation, item
search, command relevance, unsafe/no-results text, clean logs and 320/768/1024/1440
layouts. Repeat browser checks after changing content layout or search behavior.

## Required with every Nightcap change

Before completing a feature, fix, balance/content update, deployment or accepted
player correction, review its impact across the entire wiki. This is part of that
change, not a scheduled polling job. Update affected guides, Features (major
departures from Classic), home summaries, commands, generated item/zone guidance,
catalog values, status labels and Recent changes together. Check cross-links and
search. Do not rewrite unrelated pages or bump review dates without reviewing them.
If there is no player-facing impact, record that conclusion in the change evidence.

From `wiki/`, compare the recorded audit against the actual source authority:

```powershell
python -B check_refresh.py --repo PATH_TO_CURRENT_CHECKOUT --ref origin/main
python -B check_refresh.py --repo PATH_TO_TASK_CHECKOUT --ref HEAD --include-worktree
```

The checker returns 1 when scoped committed source changed, including new/deleted
files; `--include-worktree` also checks index, working copy and untracked sources.
The ledger uses `reviewed_revision` for game history and
`reviewed_wiki_revision` only on the independent wiki line. Run both
checks after a change. With `--include-worktree`, both the requested
revision and the checked-out HEAD are compared, then staged, unstaged
and new source files are included. When the two branches are merged,
review the combined source against the game baseline.

Return 2 means comparison failed. Neither a clean result nor advancing the ledger
proves live deployment: separately read current release/QA records, operational
changes outside Git and the installed skill's source references. Never advance
`content-review.json` just to suppress drift. Reconcile all affected topics first.
Unreleased work stays labeled; website publication does not authorize game changes.

Build and test the complete site, preview changed layouts, package, then publish
with the authorized guarded `update.py` flow. Verify public bytes/routes and record
the release. Update the installed Nightcap skill's wiki reference and fingerprints.
If publication is not authorized or fails, report it pending; do not call local
edits a live wiki update. New systems need source-path coverage if outside the
current review scope. `test_refresh.py` exercises real Git change detection.

November6 augment publication and exact public source overrides: `../docs/releases/augment-audit-20261106/`. Main retains unrelated source-only previews; use the recorded public source when preparing publication.
