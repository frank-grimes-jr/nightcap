# Wiki introductions and cultural recipes

December 25, 2026. Local preview from the
[December 23 public source](../ops/ascended-abilities-wiki.json). All
16 focused guides start with a definition and an EQ comparison. Cultural
armor offers six waist recipes and a filterable list of all 1,041 final
recipes for 944 pieces. A reader update adds crafting sources to the
item and recipe views. The six examples, level guidance and previous
reference anchors are available without scripts.

## Verification

* The 960-page build and all 967 archived file hashes matched the output.
  The 11 files in the private reader manifest verified separately.
* The Windows wiki suite ran 94 cases with 27 skips. The isolated Linux
  release suite passed 36 cases. All seven historical comparison checks
  and seven Node suites passed. The extended projection covered all
  cultural recipes and 255 supplies, including alternate combines,
  reusable tools, batch counts, shopping totals and equipment fits.
* Chrome on loopback passed at 1360, 375 and 320 pixels. Checked trade
  and grade selection, deity variants, ingredient and class filters,
  direct links, saved pages, section navigation, unavailable data, the
  December 25 public reader format and reading without JavaScript.
* Reviewed Start here, Features, Changes, Change Log, Tradeskills,
  the systems directory and the shared search. The item search fields
  describe existing rewards. No command, zone, rule, stat or client change.

## December 25 source review

Compared the prior review at 9b2190bab with game source 348b9fe51,
the verified public base 6ffc1b404, this wiki checkout and the separate
Monk deployment. Reviewed both branch histories and the worktree. The
runtime hooks and content receipts below establish the player changes.

* **Old Sebilis** — eaf4375a1 and cbb70cbac removed Trakanon’s Touch
  from both level 65 encounters. Integrated 82079c0be in Kunark raids,
  Features, Changes and Change Log. Keep the Fabled variant separate.
* **Sale Satchel** — b45489c65 and 5e102984b match the deployed
  stack priority. Kept ordinary bags first and Sell All protections.
  Verified the published [receipt](../ops/satchel-stacks-wiki.json).
* **Monk epic** — OVH quest scripts and receipts at bf4a91240,
  `docs/quests/kunark-epics/monk-route-live.json` and the Sky pair are
  outside the main branch. Integrated 64f476db5 with the later published
  home and epic links. Keep the level 46, held Monk and personal Kunark
  conditions. No gameplay files or state changed here.
* **Ascended clicks** — 9740068a4 and a7bcea967 plus 348b9fe51 cover
  72 shortened casts including seven replacements. Kept the published
  [timings](../ops/ascended-clicks-wiki.json), [abilities](../ops/ascended-abilities-wiki.json),
  equipment notes, helm, dungeon reward and item pages. Matched the
  launcher notes, catalog changes, timer hooks and the signed release.
  The 33 other candidates remain outside the guide.
* **Wiki and Build Lab** — retained the Loot Finder and public guide
  histories independently of the older game branch copy. Checked the
  cultural catalog, set rules and all recipe outputs, the extra slot
  masks, build calculations, Start here, directory, Features, Changes,
  Change Log and search. No new commands, item stats, zone definitions,
  reward probabilities or signed client changes. Source tools, fixtures,
  test, documentation and packaging changes in the review introduce
  no additional player behavior.

`check_refresh.py` now compares the game and maintained wiki with their
own reviewed commits. The checkout comparison also includes committed,
staged, unstaged and untracked work. A merged history must be reviewed
against the game again. These checks and deployed wiki tests are
separate from owner acceptance of gameplay.
