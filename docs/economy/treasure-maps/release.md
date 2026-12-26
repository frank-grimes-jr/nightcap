# Gilded Court and Tessa Farcoin on OVH

The owner requested main and production for live QA on December 26, 2026.
[Deployment receipt](production.json) · [Exact gameplay and recovery checks](README.md) · [Court walkthrough](../gilded-court/README.md)

The gameplay source at e02679af6 shipped with the signed notes at
d28945d0e. The release retains the separate dock repair. The Single Class
world and AA Paths at bbe4a0d37 were outside this activation. The signed game release
is 2026122601. Exit the client fully and use launcher Play. Only
`ecommons_obj.s3d` was added. The other 151 files, patch history,
executable and player settings matched on an isolated launcher upgrade.
The desktop stayed on 0.8.0, generation 2026121705.

## Evidence

The retained build matched the prior live zone. The Linux build compiled
all 149 units from scratch including the PCH, commands, Lua and Perl.
The loader, binding symbols and native receipt implementation were checked.
The new image is a single zone layer over the December 23 image.
World, login, shared memory, UCS and both cache hashes were preserved.
The Windows package, manifest, installer and preflight tests passed.
The offline 24-hunt rehearsal used simulated client and combat callbacks
with real disposable MariaDB. It charged 320,000 pp and delivered
60 individual receipts. Its injected error paths are intentional.
All 26 terrain and navigation files matched production. The existing
equipment and material prices top out at 250 pp before merchant modifiers.
The 2.5 merchant payout and fixed 1 pp former NO DROP sale stay below
the map costs even with a premium on both finds. Actual net demand,
player trades, class difficulty and Essence supply need gameplay review.

The operator verified the 7 placement scopes and all guardian identities,
the 722 existing contracts, item pools and expansion settings. Eight unused
unshared build cache entries freed 486 MB. Images, service lifetimes and
volumes were checked after each. No image, volume or backup was removed.
The single new archive directory needed explicit mode 0755 because of the
private staging umask. HTTPS retrieval and signed installation passed before
the active channel changed.

The gateway closed on an empty world. The operator checked zero again,
stopped the whole game and verified a fresh PEQ backup, scripts, caches
and signed channel on the archive disk. It saved complete scoped preimages
and afterimages, installed the court before the ledger, then installed
ten new quest bindings. Sales stayed closed through startup. The checks
verified 15 workers, 49 protected groups,
saved-state preservation, market epoch 248 to 249,
unchanged dock bindings, access zero for the command, and a healthy game.
Publication preceded the one-row sales activation. Sales read back as 1 at
revision 2026122601. Admission closed at 21:24:19 UTC and reopened at
21:29:14 UTC. All 8,561 saved-state rows were preserved.
The independent recheck confirmed all five services with no game restarts.

## Player guide

[Tunnel](https://wiki.nightcapgame.org/tunnel.html#gilded-court) and
Commands cover Tessa, with links from Home, Features, Changes and Change Log.
Release `20261226-gilded-court-v2` updated those six pages and the search index.
Verification covered all 967 public files, the home alias, search, 17 private
exclusions, dock links, both refresh timers and the rollback rehearsal.
Nginx remained running without a reload.
The separate NPC directory preview remains outside this published guide.

## First connected test

1. Fully exit EQ and use Play. On a normal account, enter East Commonlands
   and walk south from the east traders. Check the two standards, the open
   route past the campfire, all ten greetings and the existing market.
2. At level 25, hail Tessa at `/loc -1788, -82, 3.75` with 5,000 pp on
   your character and an empty cursor. A Weathered quote should expire after
   30 seconds without a charge. Use the fresh `#treasure confirm <code>`
   once and verify that a repeat leaves the balance and map unchanged.
3. Rezone and check the saved balance. Use `#treasure` and `#treasure hint`
   in the named public zone. Out of combat within 16 paces, use
   `#treasure dig`. Have a bystander check that the fight stays personal.
   A failed attempt should allow another dig for free.
4. Defeat the guardian and turn off auto-attack. Use `#treasure claim` at
   the mark or at Tessa. Check the material and prize, plus any bonus.
   Log back in and try again. Expect no duplicate charge or reward.

See the [tier and recovery matrix](README.md) for all 24 routes, Royal
access, full bags, pet combat and class balance. Use isolated fixtures for
fault injection.

## Recovery and outstanding QA

Keep the paired operator and snapshots under the private release directory
`gilded-court-20261226-v1` and its stopped backup on the archive mount.
Pause sales using [sales-off.sql](sales-off.sql). Require one changed row
when transitioning from open and check the stored value. Existing owners
must retain access to claims and the matching zone, items, scripts and
ledger. Never replay uncertain writes, restore player snapshots, or
downgrade the signed channel. Use a reviewed forward repair. No LocalDev
deployment. The rehearsal used simulated clients. Native loading, the
closed greeting and the in-game command were not tested before sales opened.
Check the closed greeting in isolation. Rendering and hails, proximity, live wallet saves,
guardian targeting and balance, reconnects, full bags and single delivery
still need an owner playthrough.
