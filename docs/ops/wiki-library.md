# Nightcap wiki system guides and database

December 21, 2026. Staged on `feature/wiki-library-1221`. The last verified
public wiki was `20261221-loot-filters-v2`. This change has no public
installation, no new gameplay release, no game reload and no client pairing.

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
  write error leave the previous file in place. The timer waits 15 minutes
  after completion. An open search tab checks again on the next query after
  15 minutes. A warning appears after 45 minutes. A missing file leaves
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

## Release and rollback after separate authorization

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
Production systemd activation, external HTTPS, scheduled refresh and owner
acceptance remain unverified for this candidate.
