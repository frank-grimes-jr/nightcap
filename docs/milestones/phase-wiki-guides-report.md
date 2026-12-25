# Wiki introductions, recipes and Build Lab

December 25, 2026. Published on the [Nightcap wiki](https://wiki.nightcapgame.org/).
The [release receipt](../ops/wiki-guides-20261225.json) and
[recovery notes](../ops/wiki-library.md) cover the separate reader and
static package. The definition and comparison on 16 system guides precede
the details. Cultural armor shows six complete belt recipes without a
network request. Filters and deep links open the full crafting tree,
shopping list, farming and buying locations, and compatible augments.

## Verification

The 960-page build passed all public link, text and historical checks.
There were 98 Python cases on Windows, 27 skipped there, with 36 release
tests run separately on Linux. The OVH stage passed 16 additional release
checks. The seven Node suites, seven historical checks and ten related
guide tests passed. Build Lab matched 6,008 extracted native healing
results. Chrome checks cover 320, 375 and 1360 pixels, both catalog
formats, changing live data on loopback, old links, saved builds, blocked
data and no-script reading. Public verification covered the search and
guide journeys, all file hashes, the home alias and private exclusions.
The [Build Lab scope](../build-lab/README.md) remains Classic level 50.
Public source lists describe possible acquisition routes and do not
guarantee stock, quest eligibility or drop success.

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
