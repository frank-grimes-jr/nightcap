# Loot Finder filters and drop locations

December 21, 2026. Local candidate on the integrated release at
`1df7f9e0e`. Public baseline `20261220-dragonstones-v1` has
[950 verified files](../items/type7-drops/publication.json). The public
finder page matched that release at review. The candidate also preserves
the [cultural armor guides](../releases/cultural-armor-20261221/README.md)
staged after Dragonstones. Check the public predecessor again before any
release. No publication, production
reader change, gameplay activation, client change or player acceptance.

## What players see

Combine partial item name or exact ID, class, item slot, stat, quality and
zone. A stat requires a positive value and defaults to highest first.
More options preserves three held classes, any or all matching and an
optional level limit. The era appears with the capture time. The raid
guide's encounter links keep the per-kill rate and a visible way to return
to all sources. A zone selection replaces that encounter scope.

The item table groups by zone, NPC name and NPC class. It displays the
level and per-kill chance ranges without adding probabilities together.
Open Location to see unique coordinates in Y, X, Z order. Separate
classes with the same name keep their own locations. Quest encounters
have no synthetic location. The selected zone appears first.

## Source and pairing

Use `wiki/loot_finder.py`, `wiki/assets/loot-finder*`, `wiki/loot_model.py`
and the accompanying tests. The older Git mirror lacked already published
quest encounters. The reader files here preserve those changes from the
retained source. The capture already selects NPC class. The projection
adds `npc_class` to each source, a grouped count when different and 27
sparse stats alongside the four existing searchable values. The
`extra_stats` list distinguishes absent fields from zeroes. Multi-zone
items carry per-zone maxima. Schema 1, legacy keys, per-kill math,
immutable detail URLs, capture queries and the 15-minute interval stay intact.

For a separately authorized release, compare the actual reader, timer,
site pointer and predecessor manifest first. Preserve newer changes.
Update the projection with the existing [reader procedure](wiki-loot-reader.md).
Check the fresh public index and one item for the new fields before
switching the static site with the [guarded updater](nightcap-wiki.md).
Old data offers four stat choices, labels cross-zone rates Best overall
and shows an unknown class as a dash. Existing pages can read the expanded
schema. Use the guarded predecessor for site rollback. Restore the previous
reader and refresh under its lock for a data rollback. Preserve open
snapshots. No game restart, database migration or client download.

## Reproduction and checks

The retained source is
`E:/EQ_Local_Dev/artifacts/cultural-armor-1221/release/paired`. Use a new
private destination. From the feature checkout's `wiki` directory run
`python -B stage_loot_filters.py PAIRED DESTINATION`. The complete site
uses `DESTINATION/wiki` for the normal build, tests and package.
The earlier mirror lacks the Kunark raid guide referenced from Tradeskills.
Use the full source for link checks and publication.

Use a private Kunark fixture with `loot_refresh.py --capture FILE --output PREVIEW`.
Run `node test_loot_browser.cjs DIST PREVIEW SCREENSHOT_DIRECTORY` with
Playwright and Chrome available. Only local files answer browser requests.
The retained candidate, package, browser captures and local data are under
`E:/EQ_Local_Dev/artifacts/wiki-loot-filters-1220` in `candidate/wiki`, the
artifact root and `preview2`. Use `20261221-loot-filters-v2.tar.gz`.
Keep raw captures, test fixtures and
operator files out of the public bundle.

* The complete 943-page build passes 24 site, language and refresh checks.
  Linux passes 56 loot, installer and recovery tests. Five Node suites
  pass. Chrome checks cover widths 320, 390, 768, 1024 and 1440.
  The retained raid guide link owns the old dragon filter bookmark.
* The December 19 snapshot contains 10,253 items. All previous index
  fields, item values, rates and sources match the preceding projection.
  Compared the added values with item, zone and NPC data. The compressed
  index grew from 323,354 to 548,646 bytes.
* Search for Ring, Paladin, Finger, WIS, Ascended, The Plane of Hate.
  Three matches in this snapshot. Check descending stat values, reset,
  an empty match, page links, retry and return from an item.
* Open item 601541. Hotof's Bracer shows five rows from 26 sources.
  The forlorn revenants have separate Enchanter and Magician rows,
  levels 56–60 and 58–60, with 14 and seven locations. Confirm keyboard
  expansion. Item 1029 has four zones. Item 17122 has a quest encounter.
* Review covered Home, Features, Changes, Change Log, search, the guide,
  encounter links and generated item and zone pages. No command, reward,
  numeric catalog, gameplay, Build Lab or release-label changes. Keep the
  cultural armor ledger baseline at `ad77650f7`. Run `check_refresh.py --repo FEATURE_ROOT
  --ref HEAD --include-worktree` from the staged wiki and review the scoped
  files again if the source changes.
