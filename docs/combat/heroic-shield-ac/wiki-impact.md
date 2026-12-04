## December 4 deployment review

The four task-owned sections now describe deployed behavior, while retaining open gameplay testing. Home, Commands, Launcher, multiclass/pets, acquisition and numeric item/zone catalogs have no changed instructions or values. Public publication remains pending; this request authorizes main/server deployment only. Historical source drift remains review-required. The earlier candidate review below is retained as dated evidence.

# Heroic STR and shield AC wiki impact

Reviewed December 3, 2026 against the current heroic-shield-ac worktree, including uncommitted source. This is a candidate, not a deployment or public publication receipt. Owner gameplay acceptance is OPEN.

## Scoped article changes

- Combat owns the candidate mechanic: cached heroic STR AC after caps, with or without a shield; default one per complete ten; mitigation is not avoidance or a flat damage percentage.
- Equipment explains accepted shield/augment AC, requirements/recommendation, worn-effect exclusion and the server Inventory MIT rating.
- Features links the candidate as **Not released**.
- Change Log records the December 3 candidate, with deployment and acceptance pending.

Each section has the `heroic-shield-ac-candidate` anchor and an explicit candidate label. Existing article-wide live/reference statuses continue to describe their existing released material; no unrelated historical review date or source ledger is advanced. Only these four JSON article files change. No release banner is added to Home or unrelated guides.

## Whole-wiki impact review

Reviewed the local authored-article inventory and mechanic references, catalog/generator boundary and publication instructions. Home/getting-started navigation remains accurate; Commands needs no new command; Launcher needs no client update. Multiclass and Pets receive no new rules because this change is player-only and preserves held-class cap selection. Build Lab explicitly excludes AC mitigation, recommended-level scaling and equipment legality, so it must not be presented as validation for this candidate. Tradeskills, loot acquisition, quests, bosses, zones, item quality, augments, defensive effect strengths and numeric item/zone catalogs are unchanged. No generated item/zone pages or catalog values need regeneration. Other authored guides have no changed instructions. Search will rebuild from the four articles when an authorized package is prepared.

The repository mirror is not the current public publication source. The installed wiki reference identifies the November 27 retained public source and the separately staged December 2 raid-native guide package. A future authorized publication must reproduce the actual then-current predecessor and apply this scoped section without losing either newer live articles or pending unrelated work. This task does not publish or claim HTTPS verification.

## Refresh gate and verification

`python -B wiki/check_refresh.py --repo . --ref HEAD --include-worktree` returned **REVIEW REQUIRED** (exit 1). Full report: [wiki-refresh.txt](wiki-refresh.txt). The ledger's reviewed date remains October 24; this is historical and current source drift, not a successful global refresh. Do not advance it to conceal unrelated review work.

`python -B -m unittest test_wiki test_refresh` from `wiki/` passed all 20 tests (57.371 seconds). The negative-ref fixture emitted its expected `fatal: Needed a single revision` diagnostic while the suite passed. These checks validate the repository candidate only, not public output, live gameplay, a current public-source rebase or owner encounter acceptance.

December 4 final repository validation: all 20 wiki/refresh tests pass after the deployed sections were updated. Current-source refresh remains REVIEW REQUIRED; production/wiki-refresh.txt retains the report. Public publication was not performed.
