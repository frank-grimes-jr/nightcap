# The Gilded Court in Sanctum Somnium

**Live for owner QA on both OVH worlds, December 27, 2026.** The owner
approved the treasury and requested main, both deployments, the launcher
and wiki. [Release receipt](gallery-release.json). The earlier
[spacing study](spacing.md) and [tunnel release](../treasure-maps/release.md)
remain historical.

## Live pairing and recovery

Main 5d98baf50 shipped on both worlds. Stop and backup procedures ran
only after both world RPCs reported zero players and the gateway had zero
sessions. Both stopped database dumps passed compression checks. Each
guarded placement applied once from its own stopped capture. The exact
afterimages matched, including public Somnium. Ten old EC checkpoints
were invalidated on regular and none on Single Class. All 9,312 unrelated
regular checkpoints and 114 protected tables per world matched across
the restart. Regular advanced from market epoch 254 to 255 and Single
Class from 5 to 6. Both had 42 offers. Runtime hashes, unchanged item
and spell caches, registration, 12 plus four zone workers and both sales
gates passed before admission resumed.

Fully exit EQ and use launcher Play. Game 2026122701 over 2026122602
retains 151 assets, replaces the EC archive and adds Somnium. The prior
client upgraded in isolation, preserving the executable and settings.
The unchanged 0.8.1 desktop, installer, signed channels and 153 managed
files passed HTTPS checks. The [wiki](https://wiki.nightcapgame.org/tunnel.html#gilded-court)
was updated after activation. These checks leave the native QA below open.

The OVH release directory is /mnt/archive/court-gallery-20261227-v1.
Keep its private stopped captures, per-world backups, manifests and
receipts. The regular image extends the retained Velious image. Single
Class uses the existing bind at /mnt/archive/nightcap-single/zone with
the rebuilt Kunark executable. Preserve both distinct pairings. Check
disk headroom before any staging. The gateway has reopened. Treat the
pre-admission inverse below as expired. Pause sales separately from
claims and use fresh preimages for forward repair. Never replay the
migration, roll back a player database or downgrade a signed channel.

## Route and layout

In East Commonlands, walk south from the eastern tunnel traders to `/loc -1780, -53`. Click the emerald chest between the two banners within 24 feet, with a clear line of sight. No payment or map is required. Arrive facing the seal. Tessa Farcoin is first on the left. The matching chest behind you returns you to `/loc -1762, -53` clear of the trigger. The other nine specialists give directions. Keep original prices, tiers, carried coins, receipts, field claims and paid maps.

Five specialists stand on each side at 10, 43, 65, 105 and 145 feet along the gallery. The minimum center separation is 21.6 feet, up from 14. The runner, compass seal and paired standards leave the center clear. The chest sits 11 feet behind the landing. The 3D preview uses stock geometry, the staged EQG meshes, review lighting and stand-ins for character scale. Check the native visuals and clicks in RoF2.

## Ownership

Each world owns its own permanent private instance 30708 of Somnium 708, version 71. Characters in one world share its gallery. No global instance routing, public expansion exception, stock encounters or loot. Preserve the original status and expansion on both zone definitions. In `server-mods/code/zone`, `gilded_court.h` specifies the route. `client_packet.cpp` checks the exact chest, state, distance, line of sight, room and entry membership. `zoning.cpp` consumes the server request once within 30 seconds, checks the instance and limits the arrival exception to members. `zone.cpp` suppresses zone points in this room. `client_process.cpp` returns out-of-bounds visitors to the landing. Prevent binding here. `treasure.inc` requires this version and instance for Tessa but leaves site handling intact.

| Location | Door database ID | Client door | World coordinates X, Y, Z |
| --- | --- | --- | --- |
| Tunnel | 999842 | 222 | −53, −1780, 0 |
| Gallery | 999843 | 223 | 300.558, −118.658, −27.028 |

## Rehearsal and pairing

Run from the game candidate. Use a fresh private directory, read-only RoF2 input and private preimages. Never install into the source client. The archive pins were reproduced with zlib 1.2.13. A different compressor can change the packed digest. Retain the pins and use the reviewed toolchain.

```powershell
$env:NIGHTCAP_TEST_ASSETS='E:/EQ_Local_Dev'
python -B tools/gilded_vault_assets.py E:/EQ_Local_Dev/Client_RoF2_Dev/everquest_rof2 <new-output>
python -B -m unittest discover -s tools/tests -p 'test_gilded*.py' -v
python -B tools/tests/test_treasure_maps.py
python -B tools/tests/rehearse_gilded_vault.py <regular.json> <single.json>
Set-Location eq-launcher
go test -mod=readonly ./cmd/nightcap-package ./internal/...
```

The packager pins both outputs. Keep all 497 original Somnium members, including the stock placement file. Four new static models reference 11 textures. Five old DXT1 headers declare a nonexistent mip chain. Only those flags change on their way to the EQG, preserving the compressed pixel blocks. Verify the two SHA-256 values below.

- `ecommons_obj.s3d` — `e8ad0c5270b6a03c07eaf9829899a01128141e3d3163dc9a6951706b6f21aa34`
- `somnium.eqg` — `7083f3706791781e0e6e1a999e25587c1f13463e140e69b652bf8ccd61f6da94`

The December 27 release uses game 2026122701 against observed game 2026122602 and desktop 0.8.1. Preserve the existing managed files, verify the replacement and the new file, and recheck the launcher upgrade from the previous manifest. Fully exit EQ before launcher Play.

## Activation and recovery

1. Obtain release approval and verify the actual two world baselines. Build each complete zone and its zone libraries against its own matched common libraries. The Client layout changed. Preserve the regular Velious rules and the independent Single Class Kunark rules. Verify the Somnium map, supported model names and both signed client archives. A rules or quest reload alone cannot activate this.
2. Pause new sales using the treasure runbook. Keep claims intact. Hold admission and stop gameplay writers under the paired maintenance procedure. Take verified backups. For each world independently capture `content_patch.capture(query, gilded_vault.SCOPES)` from the stopped target. Store complete preimages privately. Never reuse study captures, the other world's file or old immediate reversals.
3. Generate both directions using `python -B tools/gilded_vault.py forward <capture.json>` and `rollback` against that same file. Rehearse on disposable MariaDB. Compare exact before and after images. Require a free room ID, an empty version, no occupants or members, and paused sales at revision 2026122601. Review checkpoints separately for each world. Only the matched ten specialists' non-corpse EC rows can be invalidated. Leave unrelated states, wallet, inventory, journal and receipt history intact.
4. In the controlled window, apply the guarded forward migration once per approved world. Install its matching zone and `server-mods/quests/somnium/v71/999840.pl` through `999849.pl`. Retire the corresponding original EC scripts only after matching their preimages. Verify installed hashes, content, channel, correct worker counts and both health checks. Reconcile any uncertain result against the full postimage before proceeding. Reopen sales only after seller, return and paid-map checks.
5. Before admission only, the exact guarded inverse can restore the original placement with the prior binary and scripts and a compatible client. Published clients require a higher corrective release. After any visit or gameplay, preserve membership, logged-out characters and current rewards. Stop admissions, pause sales and repair forward using fresh state. Never replay old checkpoints, remove an occupied room, restore player snapshots or downgrade the journal.

## Owner QA on each world

- Start a normal character in EC. Confirm no leftover Court NPCs, intact tunnel services and patrols, correct chest materials and a clear approach. Test from outside 24 feet, behind a wall, in combat and during a trade. None should move the player.
- Enter once. Verify arrival direction, matching chest behind you, Tessa on the left, no floating feet, overlaps or missing props. Inspect the seal, runner, standards and coins. Hail all ten. Check the full lane with a large character and pets. Two players on one world should see each other. Check isolation between worlds.
- Camp inside, reconnect and return. Try the bounds and bind restrictions. Verify public Somnium and Nexus access are unchanged. Confirm an ordinary return lands off the trigger and permits another round trip.
- Verify an existing paid map, a new eligible purchase, a field claim and a partially delivered cache resumed beside Tessa. Confirm exactly one charge and no duplicate reward. Check below-level and full-inventory behavior. Keep balance and native QA open until observed.

## Evidence and guide impact

Local evidence lives under `E:/EQ_Local_Dev/artifacts/court-vault-1226/`.
The private world captures contained ten EC checkpoints on regular and
none on Single Class. Both disposable rehearsals passed forward, drift,
collision, duplicate application, blocked rollback with membership and
exact immediate reversal. The 24-map rehearsal covered purchases, field
claims, claims beside Tessa and interrupted delivery.

The ten offline Court checks include the entrance, both directions, the
ceiling and floor at every station, all 184 centerline samples and the
serialized archive. All 15 launcher packages passed. The Blender preview
loads every Court texture. A stock terrain reference to somnium_dirt_01_c.dds
was unresolved in the offline scene. The gallery and chest views showed
no missing panels after correcting the DXT1 headers. Review in RoF2.

The private `regular/` and `single/` builds used the dated Velious and
Single Class inputs respectively. Both rebuilt 149 translation units,
linked and passed the loader check. Each changes the same seven zone
files and adds gilded_court.h. The GM, Lua and Perl zone libraries were
rebuilt. Both original Single Class common libraries retain their order.
Use only the world-specific evidence. The initial combined checkout
build was exploratory. No test boot with player data was performed.

| World | Zone SHA-256 |
| --- | --- |
| Regular | `30e82901c2191edbeac966f45d7b6522b7dea37e77f103373eeb60e9219bccb0` |
| Single Class | `c945b8bb667448ada55c6282603eb5f7e65134556fcd71087ce9ea0f757fc9fd` |

Guide 20261227-court-gallery-v1 shipped from c1c850771 on the dedicated
wiki branch. All 967 files, home alias, search and 17 private exclusions
passed. Refresh any future NPC directory projection from installed data.

No item, price, drop or reward projection changes.
