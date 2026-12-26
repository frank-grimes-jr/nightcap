# Official Nightcap wiki — hosting and maintenance

Updated December 26, 2026.

## Current state

[AA paths and the two worlds](https://wiki.nightcapgame.org/multiclass.html#aa-paths)
are live in 20261226-single-class-v2 over 20261226-gilded-court-v2.
The [receipt](wiki-single-class.json) records 967 HTTPS file checks, the
home alias, search, 17 private exclusions and both live data sources.
Thirteen static files changed. Equipment, command syntax, drop rules,
item stats and the separate private player site are unchanged.

Both automatic readers reflect the regular world. See the
[library](wiki-library.md) and [Loot Finder](wiki-loot-reader.md).
Keep the same service units, private permission boundaries, timers,
Nginx configuration and separate history lock. Preserve both source
changes on the next release. Merge the separate earned Velious article
branch with these AA instructions before publishing the next guide.

## Previous crafting release

The [crafting release](wiki-guides-20261225.json) records the
December 25 reader, two scheduled refreshes and static site checks.
Preserve the original mixed CSS and historical JSON line endings
when reproducing the public package.

## Previous Dragonstones release

The [public wiki](https://wiki.nightcapgame.org/) served `20261220-dragonstones-v1`
over `20261220-prismatic-v1`. See the [stage and player checks](../items/type7-drops/dragonstones.md)
and [publication receipt](../items/type7-drops/publication.json). Recheck
the pointer and reproduce all 950 files. Preserve the [Prismatic materials](prismatic-scales/README.md)
and the [historical Changes comparison](wiki-history.md).

The existing guarded updater rehearsed rollback, preserved private downloads
and kept the five services and loot refresh timer running.

The [first Changes release](wiki-changes.md) followed
[Packwell's bags](packwell-reliquary.md#public-guide). Reconstruct those
versions only with their matching source revisions.

## November 21 Cairnwright snapshot

The official wiki served `20261121-cairnwright-v1` over `20261121-visible-ornaments-v1`. The Multiclass guide, Features, Change Log and search index cover the two spells and their client requirement. All 631 HTTPS files and five private exclusions were checked. [Release record](../releases/cairnwright-20261121/README.md)

## November 14 title guide snapshot

The official wiki served `20261114-titles-automatic-suffix-v1` over
`20261114-titles-active-v1`. Ten title/owning-guide outputs change and621 retain
exact bytes after source reproduction. All631public HTTPS hashes/headers and five
private denials verify. The guide describes automatic awards, native notifications
and equivalent suffixes; #titles is optional. The content-only publisher checks
the active title catalog under the deployment lock and preserves services,
config and client. Native player UI acceptance stays open.
[Source and recovery](../titles/automatic-suffix-20261114/README.md) ·
[Public verification](../titles/automatic-suffix-20261114/wiki-public-verification.json).

## Retained hosting snapshots

The dated snapshots below describe earlier releases. The current release and
recovery authority are above; these historical counts/pointers are not current.

- **Loot finder live:** read-only production capture, any-held-class default,
  active-era item/source/rate filtering and fifteen-minute automatic refresh.
  Owner-approved reader/timer/JSON route and HTML publication are verified.
  [Operator and recovery](wiki-loot-reader.md); [verification](../releases/wiki-loot-finder-20261022/README.md).

- **Public URL: https://wiki.nightcapgame.org/** — verified November1,2026.
- **Active OVH origin release (November 1):** `20261101-ssf-v1` over
  `20261030-hate-boss-placement-v1` (retained). Solo self-found guidance in
  Multiclass & progression, Features and Change Log; four files changed, all 499
  HTTPS hashes verify. Live source is `feature/hate-density` `b6204eef` plus
  `docs/releases/ssf-mode-20261101/wiki_edit.py`, not main's `wiki/` (main also
  carries unpublished previews). [SSF release](../releases/ssf-mode-20261101/README.md).
- **Active OVH origin release:** `20261029-keyless-doors-v1`; previous
  `20261029-hate-layout-v1` is retained for recovery. The scoped release updates
  Travel, Features, In development, Change Log and generated Hole guidance plus
  search after verified194-door/48-zone activation. Six files change,493remain
  exact; all499HTTPS hashes/security headers and five private denials verify.
 16Linux publication/recovery tests pass; no service restart or config change.
 Owner gameplay acceptance remains open. Source/evidence:
 [Keyless-door release](keyless-doors-20261029/README.md).
- **Hate Keeper:** now in East Commonlands at `/loc -1570,-346,3`, with level46
  required and the GM access restriction removed. Private Hate retains its
  entrance Keeper. Main PR299/server and466-file wiki publication are verified;
  owner confirmed relocation, Commonlands visibility and Hate travel; broader dungeon balance/full-clear QA remains separate. Evidence:
  `docs/ops/hate-keeper-commonlands-20261022/` in the gameplay release checkout.
- **Build Lab:** experimental A/B builds, supported spell/stat benefits, item differences,
  resolved abilities and priority-order testing; scope and dated fixtures are explicit.
  Verified publication: `docs/releases/build-lab-20261022/`. No gameplay changes.
- **Features:** major departures from Classic, with dedicated upgrade and crafting guides.
- **Content structure:** Features groups14 custom adventures/systems, explicitly
  including Raid/Grind and helmet quests, with short guide links; Guides owns
  current instructions; Change Log owns minor changes, fixes and dated releases.
  Keep announcements out of guide prefixes and retain old anchors. Shared compact
  type sizes and expandable references apply across the complete site.
- **Equipment:** 96 item families with four quality links each, gear/augment
  views, name/slot/level/zone filters, sorting and 12-family pagination.
- **Public hostname active:** the existing tunnel now routes the wiki to
  `http://web:8080`; its proxied CNAME was created automatically. The existing
  player-only WAF rule required no change.
- 489 articles plus All articles, Search and404 produce492HTML pages.
- The exact publication contains499files. Player access uses the current personal-code
  policy; wiki updates preserve it. October 9 IP-only descriptions below are historical.

Source and build commands: [wiki/README.md](../../wiki/README.md).
Architecture: [ADR 0059](../adr/0059-official-public-wiki.md).

## October 22 interactive handbook

Four adventure paths, instant quick search, browser-local saved guides, dark/light
reading modes, mobile navigation and reading progress now run across all 458 HTML
pages. Release notices remain intact in a home-page disclosure, including their
deep links. About documents storage/shortcuts; Recent changes announces the UI.
All 465 HTTPS hashes/security headers and five private-route denials pass.
Sixteen Linux recovery tests and actual rollback rehearsal preserve configuration,
private downloads and all service identities. No Nginx reload is needed.
[Source, verification and recovery](../releases/wiki-interactive-20261022/README.md).

## October22 Classic dungeon options and rewards

All21 maintained guides and432 generated reward routes were reviewed. Seven
dungeon guides and search now show21 dungeons/414 MAGIC items as Live testing,
with14 new Keeper locations,95 added objectives and planar utility restrictions.
All465 public hashes/headers and five private denials verify;16 Linux recovery
tests and real pointer rollback pass. Current robes2204, quest ingredients,
class armor, waypoints, catalog384values and commands remain unchanged.
[Exact deployment and player QA](../dungeons/classic-rewards-20261022/deployment/README.md).

## October 21 AA million-point and XP boost publication

Eight guides and search reflect 1,000,000 XP per AA, 10% passive, Goldwind's
retirement, Matron's free buffs and the temporary XP boost policy. All 21 guides
and 432 generated reward routes were reviewed; catalog values and command behavior
remain unchanged. All 465 HTTPS hashes/headers and five private-route denials
verify. Publication rehearsed rollback while preserving private downloads,
configuration and services. Owner gameplay acceptance remains open. Evidence:
[AA release](../releases/aa-pacing-million-20261021/README.md).

## October 19 client launch repair

Launcher, home and Recent changes explain signed game2026101901 and normal
launcher Play. The former candidate notice is removed; all other gameplay guides,
Features, commands and item/zone values are unchanged. Four public files changed
including search-index.json; all465 HTTPS hashes/headers and five private-source
denials verify. Guarded rollback rehearsal preserved private downloads, config
and all five service identities. Native gameplay acceptance remains open.
Evidence: [client contract repair](../releases/client-contract-20261019/README.md).

## October 18 cooldown and reforging corrections

The combined release preserves the published client-travel repair, adds the
verified cooldown identity guidance and clarifies built-in colors for reforging.
All465 public hashes/headers and five denied private-source routes verify. The
origin updater rehearsed rollback and preserved private downloads, configuration
and all five service identities. Thirty Linux tests and thirteen Node checks pass.
Owner gameplay acceptance remains separate. Evidence: [reforging release](../releases/reforge-colors-20261018/README.md).

## October 17 progression, combat and crafting

All 465 public hashes, origin pointer rollback and private/service preservation
checks pass. Recommended AA, 10% passive AA, Monk/duration fixes, normal death EXP,
minimum-100 stacks and 3/4/4 reforging guidance are published together. Owner gameplay
acceptance remains separate. Exact evidence: [combined release](../releases/october-17-2026/README.md).

## Dungeon guide — October 16, 2026

Raid & Grind is published as `20261016-dungeons-v1`. All 465 public hashes,
origin rollback/preservation and browser search/responsive checks pass.
See [release evidence](../releases/wiki-dungeons-20261016/README.md). No game
restart, client/cache, database, Nginx or access-policy change was needed.
Gameplay and balance acceptance remain pending.

## Features refresh — October 16, 2026

The Features hub and guide refresh are live in `20261016-features-v1`. All 464
public file hashes/headers pass; ten private/source wiki paths remain denied.
Current player-host behavior, private downloads and five service identities are
preserved. Rollback to `20261010-equipment-v1` was rehearsed; no Nginx reload.
The full [release record](../releases/wiki-features-20261016/README.md) separates
content, tests, production proof and remaining gameplay acceptance.

Every future Nightcap change requires reviewing affected content across the wiki,
including Features, commands, generated catalog pages and Recent changes. Run
`wiki/check_refresh.py` against the actual source authority and follow
`wiki/README.md`; do not blindly advance its recorded revision. No-impact changes
need a recorded assessment, and unpublished updates remain explicitly pending.

## Equipment update — October 9 EDT / October 10 UTC, 2026

The earlier `20261010-equipment-v1` was published at [Equipment](https://wiki.nightcapgame.org/items.html).
The catalog groups 384 variants into 96 families and keeps guides separate from
item browsing. All quality URLs remain reachable in static markup without JavaScript.
Mobile layouts use stacked cards; copied filter URLs and Back navigation retain
the selected view. Exact-name search recognizes all four published variant names.

The guarded content updater verified the new 461-file release, rehearsed rollback
to `20261009-wiki-v2`, and reactivated the new pointer. Nginx configuration, private
download hashes and all five container identities/start times stayed unchanged;
no reload or service restart was required. See [origin verification](../releases/wiki-equipment-20261010/origin-verification.json).
That update used `data/public/wiki/current` → `releases/20261010-equipment-v1`.
The immutable receipt is in
`/opt/nightcap/deploy/production/website-history/20261010-equipment-v1/`.

At 2026-10-10 01:01:29 UTC, public HTTPS matched all 461 file hashes and security/cache
headers. Eight private/source paths returned 404 on wiki; POST returned 403;
unapproved play access stayed 403. See [public verification](../releases/wiki-equipment-20261010/public-verification.json).
Live combined filters returned the expected two head-slot gear families at level
10 or below. Local browser checks also covered empty/reset states, pagination,
quality links, Back restoration, exact variant names, mobile cards and four widths.

Independent review identified config-drift recovery, interruption immediately
after pointer replacement, and exact variant-name search issues. All three were
fixed and regression-tested before publication; no material findings remained.

## Public launch — October 9, 2026

The authenticated dashboard added the third published application route to
`nightcap-production` (tunnel `3bc33805-1f74-487f-bc4b-621d07e8285c`):

| Order | Host / path | Service |
| --- | --- | --- |
| 1 (preserved) | `play.nightcapgame.org/connect` | `http://gateway:8080` |
| 2 (preserved) | `play.nightcapgame.org`, all paths | `http://web:8080` |
| 3 (added) | `wiki.nightcapgame.org`, all paths | `http://web:8080` |

All routes use default origin settings. Cloudflare created proxied CNAME `wiki`
pointing to `3bc33805-1f74-487f-bc4b-621d07e8285c.cfargotunnel.com` with automatic TTL.
The existing play DNS record was preserved. There is no direct public OVH A record.

The active `Nightcap allow` Block rule (`46c8a12408e64acbadc6d1d8c64b21ce`)
already restricts only `http.host eq "play.nightcapgame.org"` with the existing
approved-IP set. **No WAF, gateway allowlist, origin configuration or runtime
restart was needed for this public activation.**

At 2026-10-10 00:30:40 UTC (October 9 EDT), external HTTPS checks from OVH's
unapproved public egress passed all 461 SHA256 values, TLS validation, CSP and
`no-transform` cache headers. Eight private/source paths returned 404 on wiki;
POST returned 403. Play's homepage, channel, client archive and connection path
all remained 403 from that same source. See the
[machine-readable verification](../releases/wiki-public-20261009/verification.json).

Live browser verification passed item search (six results, exact item first),
item details/navigation, 390px item/home layouts without horizontal overflow,
desktop visual inspection and an empty warning/error console. Screenshots and
the read-only external verifier are in the local working evidence directory.

The stock Python-urllib user-agent was rejected by Cloudflare with error 1010;
the same identity reproduced the rejection in curl. Verification used installed
curl's normal identity and passed, without disabling or bypassing a security rule.

For public rollback, remove only the wiki application route and its DNS record.
There is no wiki WAF exception to reverse. Keep the existing play routes, DNS,
IP rule and gateway environment intact. Origin recovery is documented below.

Provider references: [Tunnel routing](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/routing-to-tunnel/)
and [IP allowlist custom rules](https://developers.cloudflare.com/waf/custom-rules/use-cases/allow-traffic-from-ips-in-allowlist/).

## Origin deployment and recovery

`wiki/deploy.py` is the initial installer. It refuses an existing wiki pointer or
hostname and checks the exact Nginx preimage. It uses the existing publisher's
`website-history/.lock`, validates all archive members/hashes with a 32 MB total
uncompressed budget, stores immutable releases, writes the bind-mounted config in
place, and reloads only Nginx. The initial installation used this relative
symlink so it resolves inside the container mount (superseded by the Equipment
update above):

`/opt/nightcap/deploy/production/data/public/wiki/current` →
`releases/20261009-wiki-v2`.

Receipts, manifests and config preimages are outside the public tree:
`/opt/nightcap/deploy/production/website-history/20261009-wiki-v2/`.
Final Nginx SHA256:
`03ef62717aad29884d3c1a60d800b19d0ee9cc7024fec7313d0263f37fbd046c`.

The installer activated, verified all 461 files, restored the original config,
proved wiki 404 and private downloads unchanged, then reactivated and verified
again. Both game/runtime services and all other container IDs/start times remained.
The first attempt (`20261009-wiki-v1`) failed because the traversal test required
404 instead of permitting Nginx's 400; automatic rollback restored exact original
config and hashes. A regression now allows 400 only for that malformed path.

For initial-release rollback, take the shared deployment lock and require the
current config to match the recorded final hash. Write `nginx.before.conf` bytes
back **in place**, run `nginx -t`, then gracefully reload and confirm wiki 404 plus
unchanged play resources/services. Remove `current` only after checking it points
to this release; preserve release/receipt files for diagnosis. If any other website
operation changed the config, do not overwrite it with an old preimage: prepare a
scoped inverse that removes only the wiki host. After Cloudflare activation, also
remove only the new wiki route/DNS; no IP-rule change was made.

For content updates, `wiki/update.py` reuses archive validation and origin probes.
Run the Linux deployment/update tests first, then as root invoke:

```sh
python3 update.py NEW.tar.gz NEW.tar.json NEW_RELEASE EXPECTED_PREVIOUS_RELEASE EXPECTED_CONFIG_SHA256
```

It holds the same `website-history/.lock`, checks exact Nginx bytes and the relative
current pointer, verifies the previous release and private/service baseline, then
stages an immutable release. It atomically replaces only `wiki/current`, verifies
every new file, rehearses the previous pointer, and reapplies the new release.
Nginx, DNS/WAF and game services are untouched. Any failed activation restores the
owned pointer; concurrent config is preserved and reported for attention. An
unrelated concurrent pointer is never overwritten. Receipts include the previous
target and exact manifests for recovery. Do not rerun the initial installer.

For manual content rollback, hold the shared lock, require the expected current
pointer/config, validate the previous immutable release, and atomically replace
the pointer with that previous relative target. Re-run its manifest, private-route,
private-download and service checks. Keep all release and receipt directories.

## Verification evidence

- Nine complete-site/content/package tests pass across all 457 HTML pages.
- Five source-refresh tests cover committed, staged, unstaged and untracked changes.
- Seven Node Equipment cases cover all 384 exact variant names, combined
  filters, sorting, pagination, level/slot semantics and unsafe-looking queries.
- Eight content-update tests pass on Linux, including failed activation,
  stale preimage, corrupt archive, unrelated pointer ownership, private-download
  drift, config drift and interruption immediately after atomic replacement.
- Eight deployment tests pass on Linux, including symlink cleanup when recovery
  reload fails, stale config rejection, archive traversal/symlink rejection, total
  memory bound and private-route denial.
- Six Node search cases pass: command relevance, exact item, multiple words,
  unsafe text, blank query and index-load failure.
- Browser: item search and quality links, Enter submission, command ranking,
  no-results/unsafe text, clean warning/error log and 20 overflow/title checks
  across five page types at 320/768/1024/1440 widths. Desktop and 390px layout were
  visually inspected. Articles and navigation are server-rendered static markup;
  search includes a no-JavaScript index alternative.
- Independent hosting review found lock, rollback and aggregate-memory issues;
  all were fixed. Second review found no remaining material contract violation.
- Local working evidence: `E:/EQ_Local_Dev/artifacts/nightcap-wiki/`.

No gameplay, client, database or original player-guide content was changed.
