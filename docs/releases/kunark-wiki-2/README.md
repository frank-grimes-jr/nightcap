# Kunark expedition wiki release, December 17, 2026

Published 20261217-kunark-expeditions-v2 at https://wiki.nightcapgame.org/
over 20261217-earned-kunark-v1. Gameplay source 6c5948967 includes e42982ebc,
9a98d3e7d and 90d6c5854. public.json contains only
merchant stock, coordinates and journal objectives. Reviewed all 210 additions
against class routes, 33 bosses in each mode and 42 placements against the
installed data. Checked the four unlock objectives, final hail and VP seal.
No gameplay, catalog values, protected downloads or client changes.

Use a clean copy of the retained public v1 stage, after reproducing all 661
hashes. Run guides.py ORIGINAL/wiki COPY/wiki with Python. From COPY/wiki run
python build.py --package ABSOLUTE/20261217-kunark-expeditions-v2.tar.gz.
Run verify.py on that archive. Use the installed locked update.py with the
verified predecessor and config hash. Keep the release manifest alongside
the browser scripts and stage/wiki/dist. Run node visual.cjs before the
switch, then node visual.cjs live and node all.cjs with Playwright and Chrome.

654 pages and 27,021 references passed. Five JS suites passed. Python passed
24 of 27. The previous public content already had development labels in pages
and search and one long instruction in kunark-equipment. Compared both versions
for unchanged status matches and sentence violations. Preserve preview labels.
check_refresh.py still reports the October 24 historical review backlog.
No blanket ledger advance or publication of unrelated source previews.
Chrome checked 320, 360, 768, 1024 and 1280 px. Search and the progression
link passed. See verification.json. Gameplay acceptance remains separate.
