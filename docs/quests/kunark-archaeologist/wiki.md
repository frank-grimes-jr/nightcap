# Kunark Archaeologist wiki review

December 20, 2026 · Gameplay live on OVH for player testing. The [guide and ten
reward pages](https://wiki.nightcapgame.org/kunark-archaeologist.html) shipped
in [the Changes release](../../ops/wiki-changes.md). Player QA remains open.
The following draft notes describe the earlier private build.

The OVH pointer still selected the Reliquary predecessor at preflight.
Main 75767aa02 reproduced its 661 files and rebuilt all 672 draft files.
The source review includes the three catalog inputs, quest plugin, tests
and deployment evidence. Keep the older review backlog visible.
The private guide and ten reward articles now have the Live testing
label and link their source metadata to the production receipt. All 672
rendered files stayed byte-identical. The scheduled Loot Finder refresh
produced snapshot 2ee83630875787fc. It includes all four new wearable
or wieldable drops, IDs 910701, 910704, 910728 and 910729. The other 23
new monster drops are quest components outside its equipment and bag
filter. The private guide lists them. No static pages were published.

The source for this guide is the retained [Reliquary release](https://github.com/frank-grimes-jr/nightcap/blob/91a8ffd42/docs/ops/packwell-reliquary-wiki.json).
`tools/archaeologist_wiki.py` builds on a private copy. It checks the manifest
digest and reproduces all 661 published files before it changes the copy.
It has no publish step.

## Player coverage

- The quest guide links ten reward pages to ten walkthroughs. It includes
  starting locations, hand-ins, faction changes, all five container recipes
  and the monsters that supply the components. Coordinates use the game's
  Y, X, Z order.
  Kuughrak and Kaelana each require a separate journal.
- Each character can earn the suffix on any one completion. The first
  completion of each quest on the server gets an announcement. Hailing an
  eligible NPC checks progress and recovers an omitted title grant.
- Home, Features, the Kunark guide, Kunark equipment, travel, Titles,
  Commands and Recent changes link the new material. The guide covers
  `progress` and `assistance` as NPC dialogue. The existing `#titles`
  command retains its core catalog.
- The item pages report base values and matching classes. The
  [equipment policy](../../releases/equipment-race-policy-20261016/README.md)
  allows any playable race on matching equipment. The generator uses the
  December 20 PEQ values for Ivyshae Blade 6287, spell names and faction names. Recheck
  them if content changes. Distinguish the quest Staff of Pain 910767 from
  36821 and Iryal's Ancient Blade 910771 from 20670.
- These are quest rewards. Classic Hunt catalog values, rates and zone
  pools stay unchanged. The separate Loot Finder refreshes on its own
  timer. Check eligible monster drops there. The guide owns NPC
  exchanges and quest combines.

## Reproduce the draft

From the feature checkout, choose a new private directory under the workspace.
The example assumes the December 19 source is still the reviewed predecessor.

```powershell
$repo = (Get-Location).Path
$base = 'E:/EQ_Local_Dev/artifacts/reliquary-live-1219/publication/stage/wiki'
$draft = 'E:/EQ_Local_Dev/artifacts/archaeologist-1220/wiki/new-review'
python -X utf8 -B tools/archaeologist_wiki.py $base $draft
python -X utf8 -B tools/tests/test_archaeologist_wiki.py
Set-Location "$draft/wiki"
python -B check_refresh.py --repo $repo --ref HEAD --include-worktree
python -X utf8 -B -m unittest test_wiki test_public_language test_refresh
Get-ChildItem -Filter 'test_*.cjs' | ForEach-Object { node $_.Name }
```

The December 20 draft produced 665 HTML pages and 672 files. It added 11 pages,
changed nine articles, the directory, sitemap and search index, and
retained 649 identical files. The private overlay replaces two Combat
labels with player-facing wording and preserves the test encounter context.

All five guide tests and five Node suites passed. Of the 24 site checks,
22 passed. Two public-language checks on visible text and search still
report pre-existing labels, including the actual Play Hailstone preview
action in Features. The candidate reduces visible matches from 15 to 13,
adding none. Keep the other seven pages under review before publication.
Links, fragments, numeric catalogs, sentence length and source-drift
detection passed. Browser acceptance and release verification are open.

`check_refresh.py` reported **REVIEW REQUIRED** against HEAD plus worktree
changes, including the three quest configuration files. The October 24
ledger covers these paths and retains its historical backlog. Do not
advance it solely for this feature.

Before publication, check the current public pointer and rebase if it has
changed. Refresh the draft from the accepted game configuration, check
the evidence, update private release labels and the actual change date,
then use the [guarded wiki process](../../ops/nightcap-wiki.md) under
separate publication authorization. Preserve loot refresh and private routes.
