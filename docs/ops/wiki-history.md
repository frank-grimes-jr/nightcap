# Changes and the historical source review

December 20, 2026. Published [Changes](https://wiki.nightcapgame.org/changes.html)
and the related guides in `20261220-history-v1` with the owner's approval.
The [receipt](wiki-history.json) records the hashes, source range, exclusions
and deployment checks. The game server, launcher, database, client files,
loot capture and website configuration did not change.

## Review boundary

The October 24 ledger at `01fd04b93` flagged 4,144 paths through
`4e59d81a6`. This includes the current integrated game source at
`894b67622` and the [first Changes release](wiki-changes.md). The difference
from that game revision consists of wiki and documentation work. Compared
the entire tree as well as the ledger scopes. The additional 77 paths bring
the total to 4,221. The receipt also lists eight paths touched in history
with no net difference. These covered two deployment files, an intermediate
gear audit, four obsolete Hate reward pages and the duplicate Hate zone.
Use one Plane of Hate for completion credit and the current layout for new runs.

Reproduce the path inventory on the feature checkout with
`python -B wiki/changes/review_history.py PRIVATE_DIRECTORY`. It reads the
fixed Git objects, checks the receipt and writes a private path map and
evidence extracts. The digest covers ordered paths, group names and blob IDs.
The map assigns one owning group to each path for counting. A change can
affect many guides. The [group table](../../wiki/changes/review_history.py)
and receipt give representative comparison links for each system. A file
match alone establishes neither player impact nor deployment.

The player comparison describes current behavior by topic. It combines
related fixes, tests, client support and deployment evidence. The dated
Change Log retains earlier behavior. Features, Home, Commands and the owning
guides link the additions. Item and zone pages retain the same catalog
values. Equipment, Zone Hunt and Class guides explain the rules those
values use. Search and the sitemap still include Changes.

## Decisions and evidence

* **Classes, AA and pets.** Reviewed the [December 5 release](../releases/thj-aa-completion/README.md),
  [rank policy](../releases/thj-aa-completion/POOL.md), glyphs, Consume Item,
  [armory custody](../releases/thj-aa-completion-20261205/dimensional-armory.md)
  and [deployment](../releases/thj-aa-completion/ops/production-status.json).
  Covered five added families, grant restrictions, charges, class access,
  tracking commands, pet gear, execute limits and shared critical bonuses.
  Corrected Mastery of the Past and Volatile Mana Blaze. Keep the 2,111 ranks
  and 573 families dated to that release. Additional AA and later expansion
  access cannot be inferred from archive entries.
* **Combat.** The [November 3 removal](../releases/no-death-touch-20261103/README.md)
  covers spell lists and scripts. The [deployed status](../status.md) also
  records 17 production list entries and eight scripted casts. Published
  Death Touch in Changes, Features, Combat and Change Log. Reviewed healing,
  DoT ticks, direct cast versus proc scaling, timed buffs, Kick, Frenzy,
  Backstab, ranged damage, Twin Grip and raid pressure against the dated
  November 12 through December 17 entries. Keep normal death, Sacrifice,
  resurrection and ordinary boss attacks distinct.
* **Gear and loot.** Reviewed [Classic paths](../items/classic-equipment-paths/README.md),
  [raid effects](../items/classic-raid-focus/README.md), worn ATK, sockets,
  Hunt stacking, raid trophies, quest rewards, visuals, training, quality rolls
  and [Packwell's bags](packwell-reliquary.md). Documented item loss, binding
  and the cost of Item Attunement. Kept ordinary, Hunt and completion rolls
  separate. Only a spacing and punctuation repair affected Zone Hunt's
  quality sentence. Recipe requirements, resale and exceptions still apply.
* **Adventures and progression.** Compared the later [deployment entries](../status.md)
  with private Kunark rehearsals. Covered Keeper resets and claims, High Keep
  rescue faction, public versus private objectives, access seals, healing and
  mana rules, epic exchanges, dragons, Archaeologist, the Vigil, Ashen Compact,
  Last Lantern, titles and faction. Follow the class, encounter, item and
  zone links for individual names, routes and rewards. Recorded the Hailstone
  requirement for Cairnwright and personal Kunark access.
* **Services and interface.** Covered the tunnel, Restora, ports, doors,
  keyless travel, trade, player listings, limited NPC offers, merchant pages,
  crafting, inventory protection, notes, loot controls, casting bar, managed
  file repair, client display, commands, Build Lab and Loot Finder. Launcher
  and server pairing follow the respective release records. No update,
  reload or reconnect is required for the wiki change.
* **No separate player rule.** Build and backup procedures, service capacity
  experiments, internal administration, research captures, launch rehearsals,
  GM-only commands, discarded designs and test fixtures do not grant abilities
  or change rewards. Excluded proposed expansion access, isolated encounter
  trials, archive-only rewards and spell acquisition audits with no deployed
  change. Earlier candidate notices and instructions to publish in dated
  reports do not override later evidence. Manual gameplay acceptance remains
  separate.

## Source and future edits

Check the current production pointer first. The full retained source is
`E:/EQ_Local_Dev/artifacts/wiki-history-1220/release/stage/wiki`. Preserve
its fixtures and private ledger. The repository mirror predates the current
shell. The archive and manifest sit under the same `release` directory.
Rebuild all 673 files before editing. Compare the normalized manifest with
`20261220-history-v1.tar.json`. Use a new copy for the next revision.

For exact reconstruction only, copy the retained `20261220-changes-v1`
stage from `artifacts/wiki-changes-1220` at its published state. From this
checkout run `python -B wiki/changes/history_update.py COPY_OF_WIKI`.
The one-time update replaces the desktop sticky rule with a native, closed
details element before the article. It retains topic order and links. Do
not reapply this installer or the December 19 installer to the current stage.
For ongoing edits update [topics.json](../../wiki/changes/topics.json),
render with [article.py](../../wiki/changes/article.py) and revise linked
articles. Preserve category IDs and private source evidence.

Run the active stage's `check_refresh.py --repo PATH_TO_FEATURE --ref HEAD --include-worktree`
for the integrated documentation checkout. The private ledger includes the
wiki release work. If a gameplay branch lacks those documentation commits,
compare new gameplay changes from `894b67622` as well. Inspect actual deployment
and outside-Git operations before advancing the ledger. Never reset the
ledger to an older source branch to suppress review findings.

Build in the retained copy. Run the wiki, public-language and refresh suites,
all five Node suites and `python -B wiki/changes/test_changes.py PRIOR_WIKI NEW_WIKI`
from the feature checkout. The six comparison checks cover old anchors, every
topic link, normal flow, closed index markup, review links and preserved data.
The private package passed 16 Linux deployment and recovery checks. The
guarded updater rehearsed rollback to `20261220-changes-v1`. All 674 HTTPS
routes matched, including the root alias. Fifteen private probes were denied.
The loot timer remained active. No Nginx reload or service replacement occurred.
The owner's browser exclusion was observed. The layout checks inspect published
HTML and CSS and do not establish visual or in-game acceptance.
