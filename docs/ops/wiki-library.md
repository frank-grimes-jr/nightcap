# Nightcap wiki system guides and database

## Guide and crafting preview

December 25, 2026. Local branch `feature/wiki-guides-1225` starts at
`6ffc1b404`, the [December 23 publication](ascended-abilities-wiki.json).
This integrates the crafting work from `7cf3e593c` with the public articles.
It excludes the separate Monk and Trakanon drafts. No production change.
The December 21 release details below are historical.

The public cultural guide, search index and both shared assets matched
the previous build over HTTPS on December 25. The 16:20 UTC public library
and the December 21 15:55 UTC extended projection agree on the shared
fields for 1,041 recipes and 944 graded pieces. The latter supplies the
local farm routes, gathering spots, spells, returned tools and ornaments.
Source lists describe possible routes. They cannot guarantee stock or
eligibility. The six worked recipes come from the December 25 catalog.

Before a future publication, reconcile the source review and any intervening
releases. Check the current pointer, exact file hashes and config again.
Rebuild the private reader using `library_bundle.py`, including
`craft_sources.py`, its matching capture and projection, and the seed.
Rehearse it with current content before switching. Preserve the installed
timer, prior reader, last good library, Loot Finder and private routes.
A reader upgrade needs its own checked replacement with preimages under
the shared website lock. The initial installation and full removal steps
below assume different starting states. Never replace the library by
publishing a local snapshot. Verify the new fields and two scheduled runs
15 minutes apart before switching the static site via the guarded updater.
Verify public hashes, old links, the reader time and denied paths again.
On recovery revert the static site first, then restore the verified reader
and previous projection together under the lock. No gameplay SQL, game
restart, client update or change to refresh frequency is required.

### Player checks

* From Start here open Cultural armor. Compare each grade in Smithing,
  then switch to Tailoring. Verify that the selected grade is retained.
  Try the Imbued Field Plate Girdle for Mithaniel Marr. Only the variant
  with an Imbued Diamond should appear for recipe 27826.
* Open the full tree. Search for Luminant Heraldic Breastplate. Expand
  the Sarnak Blood sources, check the six large bricks in the shopping
  list and compare Type 7 gems with chest trophies. A waist piece should
  offer waist gems and no chest trophy.
* Choose Druid, Karana, Waist, Mastercrafted and Tailoring. Select recipe
  3311. Confirm the Stormreaper Boned Belt and High Quality Brute Hide.
  Open the level 60 bonus from an old bookmark. Repeat on a phone.
* Block the catalog in the test browser. Verify that the six examples
  still work and the lookup offers a retry. Disable scripts and check
  the six complete recipes, level notes and older sections.

## Initial library release

December 21, 2026. [Nightcap Wiki](https://wiki.nightcapgame.org/) now serves
`20261221-library-v1` over `20261221-loot-filters-v2`. The static package
has 967 files. The independent reader and its timer are installed on OVH.
See the [verification receipt](wiki-library.json). The publication changed
no gameplay, game service identities, client pairing or private downloads.

## Scheduled refresh observation

On December 21 the timer fired at 14:50:00 and 15:05:00 UTC, 900 seconds
apart. The first run finished at 14:50:16. The second waited for the
in-progress Loot Finder refresh, as specified by the unit's `After` ordering.
Loot Finder finished at 15:05:13.447 and the reader started at 15:05:13.465.
It completed at 15:05:29. The next timer trigger remained 15:20:00.
Distinguish timer cadence from the capture time shown in search.

Both scheduled responses and the initial manual capture had distinct hashes.
For each, the public HTTPS content matched the production file after decoding.
Desktop and phone search passed again using the second automatic capture.
All 967 static files and the home alias matched the release over HTTPS.
All 15 tested exclusions returned 404.

## Production checks and recovery

* The shared publisher lock protected the reader installation and static
  release separately. Only the web service configuration needed a reload.
  Both route and pointer rollbacks were rehearsed. Production protected
  resources matched before and after both operations.
* With the host clock in UTC, check `systemctl list-timers nightcap-wiki-library.timer`
  and `journalctl -u nightcap-wiki-library.service --utc`. A successful
  oneshot is inactive between runs. Compare its captured value with the
  [public JSON](https://wiki.nightcapgame.org/library-data/index.json)
  and the search page. Compare successive automatic starts, excluding
  the initial manual capture. The Loot Finder has a separate timestamp.
* From `wiki/`, run `node test_library_browser.cjs --production` with Chrome
  and Playwright. This reads the official site at desktop and phone widths.
  Compare the returned capture time with the service journal. The test
  simulates one data outage in its browser only.
* Use the current service snapshot when diagnosing search. A failed capture
  keeps the last good data. Check the loot timer, source era, status and
  class seed, grade counts, free space and service result before retrying.
  A guide or comparison edit needs a static rebuild and publication.
* The private production records are under
  `/opt/nightcap/deploy/production/website-history/`. Directory
  `20261221-library-ops-v1` contains the reviewed installer, updater,
  bundle, archive and hash lists. Directory `20261221-library-reader-v1`
  retains the config preimages, installed hashes, protected baseline and
  route receipt. Directory `20261221-library-v1` holds the static manifest and
  activation receipt. Keep these private. Verify `OPS.SHA256` and
  `SHA256SUMS` before using the retained tools.
* For a separately authorized full inverse, first restore the previous verified
  static package using the guarded updater under a new release name. Verify
  the active pointer and config preimages. For the reader inverse, use
  `python3 -B library_install.py --rollback ../20261221-library-reader-v1`
  from the private operator directory. It takes the shared lock, checks
  hashes and overrides, stops only owned units, restores the configuration in
  place and retains data and receipts. Stop for review if later changes
  conflict. The first-install operator refuses existing paths.

## What to maintain

* Edit the owning articles and the section lists in `wiki/systems.py`.
  Start here keeps the first character steps. Systems links directly to the
  named guides. The static builder creates 960 pages, 957 article records,
  section anchors and the 214 comparison rows. Original URLs and fragments
  stay valid. Changes, Features, Home, Recent changes and the two item
  generators have been reviewed together. No command, zone, item value,
  loot probability or class rule changes result from this work.
* Search and quick search share `assets/library.js`. Use keys such as
  `search.html?kind=item&id=623887` and `search.html?kind=recipe&id=31508`.
  Category, class, position, cultural grade, deity, skill, zone and page
  filters survive navigation. Reward metadata comes from the same generator
  as the four quality pages. The guide index ships with each HTML release.
* The service projects item definitions from effective drops, eligible
  recipes and merchant lists. It also includes enabled non-quest recipes
  for supported tradeskills, eligible spawn definitions, known loot dragons
  and canonical class spell levels through the current cap. Loot Finder
  owns detailed drops. Script-only rewards, actual spawn state, faction,
  item race eligibility, learning rules and individual account access can
  differ. A recipe entry alone does not prove all ingredients are attainable.
* `library_capture.py` uses a fixed read-only transaction through the existing
  private [Loot Finder connection](wiki-loot-reader.md). No player tables,
  search inputs or arbitrary SQL go to this reader. `library_index.py` applies
  era, content, status and identity checks. `library_seed.py` reads the canonical
  spell class header, Cairnwright constants, cultural output catalog and deity
  mappings. Rebuild the private bundle after reviewed changes to those sources,
  supported eras, reader logic or the Loot Finder data contract.
* The single gzip file switches with an atomic replace under an exclusive
  process lock. A stale or mismatched loot capture, unexpected shrinkage,
  changed Kunark grade counts, lost trophy sockets, missing recipes or a
  write error leave the previous file in place. The persistent UTC timer
  fires at minutes 05, 20, 35 and 50 with one-second scheduling accuracy.
  The read-only route revalidates on request and repeats the virtual host
  security headers. An open search tab checks again on the next query
  after 15 minutes. A warning appears after 45 minutes. A missing file leaves
  article, rule and published reward search intact.

## Reproduce privately

Run in `wiki/`. Use new private output paths outside the static build.

```powershell
python -B build.py
python -B -m unittest test_library test_wiki test_public_language test_refresh
node test_search.cjs
node test_experience.cjs
node test_library.cjs
python -B library_bundle.py PRIVATE_READER
python -B library_refresh.py --seed PRIVATE_READER/seed.json --capture PRIVATE_CAPTURE.json.gz --preview PRIVATE_PREVIEW
node test_library.cjs PRIVATE_PREVIEW/library-data/index.json
python -B preview_loot.py --port 8789 --library PRIVATE_PREVIEW/library-data --loot PRIVATE_LOOT/loot-data
```

In a second shell in `wiki/`, use `node test_library_browser.cjs` with
Playwright and Chrome for the loopback preview. This preview uses a fixed
capture. The private gzip fixture contains a `raw` value from
`library_capture.read()` and a `loot` value decoded from the same period's
current Loot Finder index. Never add fixtures, the seed or service files
to the site. Use the ordinary `build.py --package` process for the static
site. See [the decision](../adr/0095-wiki-system-guides-and-search.md).

## First installation procedure used for this release

1. Recheck the public pointer, hash manifest, active source and current host
   configuration. Review all drift and outside-Git changes. Check the existing
   loot timer and latest capture. Record service identities, protected downloads,
   public URLs and private exclusions. Keep prior bytes and manifests privately.
2. Under the common `deploy/production/website-history/.lock`, stage the
   checked bundle in a new private directory. Verify `sha256sum -c SHA256SUMS`.
   Use a root-owned `/opt/nightcap/wiki-library` and publish only to the
   separate 0755 directory `/opt/nightcap/deploy/production/data/public/wiki-library`.
   Check for preexisting units, drop-ins, paths or route ownership before
   installation. Stop if the recorded preimages differ.
3. Install the paired service and timer under `/etc/systemd/system`. Run
   `systemctl daemon-reload` then `systemctl start nightcap-wiki-library.service`.
   Verify a newly dated valid `index.json.gz` on disk and compare the
   projected values to the reviewed release. Leave the timer disabled until
   route checks pass.
4. Add only `library-nginx.conf` inside the wiki server block. Preserve the
   bind-mounted inode. Test nginx configuration before a web-only reload.
   Check the exact JSON route with and without gzip, compare decoded bytes
   and verify that the .gz suffix, dotfiles, other paths, writes, private host
   and other hostnames have no access. Rehearse restoration of the saved
   config, verify the route is absent, then reapply the checked fragment.
   Confirm unchanged downloads, service identities and Loot Finder.
5. Enable `systemctl enable --now nightcap-wiki-library.timer`. Check
   `journalctl -u nightcap-wiki-library.service` and prove a subsequent
   timer-driven capture. Release the lock before the guarded
   [static updater](nightcap-wiki.md) acquires it. Use the new config
   digest. Verify public hashes, guide deep links, game search and mobile
   behavior. Keep the release receipt distinct from owner gameplay acceptance.
6. For recovery restore the prior static release through its guarded inverse.
   Under the shared lock disable and stop only the owned library timer and
   service. Check for concurrent changes before restoring the exact config
   preimage in place, validating and reloading the web configuration. Confirm
   the route is gone and recheck protected resources. Preserve the private
   receipt and previous good data. Leave the independent Loot Finder intact.

## Local evidence

The staged guide source combined the verified crafting release and the newer
[armor tuning](../items/cultural-tuning/README.md) through `1cc70f254` with
the retained Loot Finder. Rebuilt Equipment, Tradeskills and Changes match
the corresponding tuning stage. The Home, Features and Change Log links
point to the dedicated guides. This is an editorial and reference update.

Read-only captures at 13:32:33 and 13:42:42 UTC bracketed the verified
13:40:23 reopening. The latter paired with Loot Finder at 13:40:39. All 944
armor grades, AC, HP, mana and magic resistance matched the release CSV
before and after. Exactly the expected 279 pieces changed. Checked 14 supply
recipes, 41 trophy hosts and the three special robe conditions. The latest
catalog has 31,160 items, 18,301 recipes, 11,767 NPCs and 1,879 spells.
Two passes through the reader entrypoint with private fixture input in an
offline Linux container produced the expected second generation byte for
byte. It was 1,092,861 bytes compressed. The isolated nginx test returned
200 on GET, 404 for the .gz suffix and 403 on POST.

The library units exercise input boundaries, shrinkage, stale data and
interrupted replacement. Linux release tests, the seven historical comparison
checks and all six browser-script suites passed. Headless loopback coverage
includes 375 and 1360 pixel widths, keyboard intent, the breastplate recipe
and its subcombine, four-quality comparison, filter reuse, Back, a dragon's
loot link, class levels and guide fallback.

The inherited Build Lab provenance test fails on the integrated source.
`zone/effects.cpp` and `common/ruletypes.h` under `server-mods/code` have
moved since its frozen formula audit. All three tests pass with the paired
archive. The public simulator, pins and formula data were left intact.
The [production receipt](wiki-library.json) records service and public checks.
Owner gameplay acceptance remains separate.
