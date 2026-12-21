# Changes by category

December 20, 2026. The owner authorized the verified wiki update, including
linked guides. [Changes](https://wiki.nightcapgame.org/changes.html) shipped in
`20261220-changes-v1` over `20261219-reliquary-v1`. See the
[release receipt](wiki-changes.json). No gameplay, client, database, Loot
Finder reader, cache, website configuration or service changes were required.

## What players see

The Changes tab and sidebar link appear on every page. The guide uses the usual
RoF2 experience as a comparison because a client version alone cannot specify
server rules. Its four topic groups contain 19 categories and 116 comparisons.
Each row links to instructions. Compact screens stack the two descriptions.
All navigation and comparison content works without JavaScript. Features remains
a short directory. The Change Log retains dates and existing bookmarks. Home,
Getting started, the guide directory, search and the sitemap include Changes.

Scope is current player-facing rules, features and exceptions. Routine fixes,
operator actions and retired designs stay outside the comparison. Do not infer
that every item differs from stock or that any other RoF2 server uses these rules.

## Source and reconstruction

Use the verified release source in
`E:/EQ_Local_Dev/artifacts/wiki-changes-1220/release/stage/wiki`.
Check the active pointer first. The sibling release manifest is
`release/20261220-changes-v1.tar.json`. Keep the entire stage including the
private input fixtures. The retained copy supersedes the earlier standalone
drafts. The Git wiki mirror predates this layout.

In this checkout, [topics.json](../../wiki/changes/topics.json) contains the
comparisons. [article.py](../../wiki/changes/article.py) creates the article
and installs navigation and [styles](../../wiki/changes/changes.css).
[stage.py](../../wiki/changes/stage.py) composes the reviewed drafts and guide
changes. The one-time reconstruction below builds a new private directory from
the previous source. Do not replay it against the release that already has Changes.

```powershell
$previous = 'E:/EQ_Local_Dev/artifacts/reliquary-live-1219/publication/stage/wiki'
$destination = 'E:/EQ_Local_Dev/artifacts/wiki-changes-1220/reproduction'
python -X utf8 -B wiki/changes/stage.py $previous $destination
python -X utf8 -B wiki/changes/test_changes.py $previous "$destination/wiki"
$repo = (Get-Location).Path
Set-Location "$destination/wiki"
python -X utf8 -B check_refresh.py --repo $repo --ref HEAD --include-worktree
python -X utf8 -B -m unittest test_wiki test_public_language test_refresh
Get-ChildItem -Filter test_*.cjs | ForEach-Object { node $_.Name }
```

For later updates, use a fresh copy of the current verified source. Maintain the
topic rows, guide links and date together. Generate the article with
`article.article()` from this checkout's `wiki/changes` directory. Compare it
with the current article before saving the reviewed JSON in the new copy.
Keep category IDs stable. The initial installer adds the shell and CSS only
once. Use the [guarded content updater](nightcap-wiki.md) for an approved
release. For recovery, require the exact current pointer, config and prior
manifest. Preserve concurrent releases and all private paths.

## Evidence and coverage

- Gameplay source and dated receipts through `894b67622` plus the 661-file
  Reliquary baseline. Reviewed the linked article inventory, site-wide links,
  directories, commands, history, release labels and catalog boundaries.
  [Archaeologist](../quests/kunark-archaeologist/production.json) adds the
  quest guide and ten reward pages. The guide uses the validated quest data.
  All prior item and zone article bodies, numeric catalog inputs, search
  code, Build Lab and loot reader stayed unchanged.
- Reconciled [travel](kunark-travel.md), [the Hole](../quests/kunark-hole/README.md),
  [Hate Grind](../dungeons/hate-grind/production.json),
  [tunnel offers](../economy/tunnel-market.md), [Safe Fall](safe-fall/README.md),
  [Dawn helm](../helmets/dawn-white-wings.md) and
  [Defender](../items/fiery-defender-flame-edges.md). Preserved earlier anchors.
- [Command and bag implementation hashes](packwell-reliquary-live.json) match
  the LF source for `command.cpp` and `gm_commands/sort_bags.cpp`. These
  supersede the earlier bag sorting candidate note for the commands included here.
  Other sources include [Twin Grip](../combat/berserker-twin-grip/README.md),
  [direct heals](../combat/direct-heal-channeling/README.md),
  [AA](../releases/thj-aa-completion/README.md),
  [Item Attunement](../releases/item-attunement-all-20261204/README.md),
  [rounding](../items/stat-rounding-scope-20261206/README.md),
  [Prismatic recipes](../items/classic-prismatic/README.md),
  [sockets](../dungeons/sockets-20261209/README.md) and the dated CHANGES entries.
- Four comparison tests, 24 wiki tests and five Node suites passed. The two
  old language failures cleared without changing the checks. The new tests
  compare every prior fragment and exercise category coverage, search records
  and unchanged reward pages. Six direct search queries returned Changes first.
  The 16 Linux deployment and recovery tests passed. Browser rendering was
  not exercised. Player acceptance of individual game mechanics stays separate.
- The October 24 source ledger still reports REVIEW REQUIRED. The audit
  includes historical changes across the project. This review covers the
  guide and published differences and leaves the original ledger intact.
  It does not certify every historical change as deployed.
- Origin verification included a return to the previous pointer and a second
  activation. Public HTTPS matched the 673-file manifest plus the home route.
  Eleven private paths remained blocked. The service identities, private
  downloads, Nginx file and active loot refresh timer were preserved.
