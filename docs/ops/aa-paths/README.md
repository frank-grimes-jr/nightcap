# Nightcap - Single Class

This is a second world on the existing Nightcap server list. Use the same
launcher access code and private login. Select **Nightcap** to play the existing
multiclass characters or **Nightcap - Single Class** to start fresh. The second
world has independent character slots, banks, gear, currency, flags, guilds,
market stock and progression. There is no transfer or password sync.

## Player flow

On the second world, your starting class is your only full class.
Hail the Ancient Chronicler in East Commonlands or Plane of Knowledge.
Choose a Specialization and a different Affinity. Review the preview and
confirm both at once. Use #classes to check the result. Revisit the
Chronicler out of combat to change one path at a time. Leaving both paths
unselected grants only the starting class. The standard world retains its
normal class choices and has no AA path option.

## Release boundary

The owner requested a separate world, then approved promotion to main
and activation on OVH for live QA on December 26. That approval covered
this release and a gateway switch at zero occupancy. Connected QA remains open.

- The original game owns login_accounts, login_server_admins and
  login_world_servers. It runs the only loginserver. World registration
  uses its own untrusted admin with a separate secret. The normal world
  service resolves each authenticated local login ID to a world-local
  account. World status, bans and entitlements require separate review.
  Never duplicate login_accounts or import existing characters.
- The launcher listens on 127.77.0.1 for shared login UDP 5998 and
  Nightcap world, zone and chat. 127.77.0.2 hosts only Single Class UDP
  9000, 7000-7030 and 7778. The second set uses a 10000 offset in the
  tunnel header only. A missing second target must never send a packet
  to the original game. The private second world contacts game TCP 5998
  for registration. No host ports or new public routes are required.
- NightcapSingle is the short name consumed by the zone. It requires its
  own character_multiclass check constraint and AA columns. A normal
  world uses the original schema. The native slot setter, release, adoption
  and Chronicler all reject full classes in the new world.
- A single launcher carries both worlds. Rebuild and sign the desktop,
  gateway and proxy as a tested set. Desktop update must precede any
  listing of the second world. An old launcher cannot bind the second
  address. Verify server select, zoning, UCS, switch-back, loss of the
  second target, two independent character lists and no cross-world UI
  state using one disposable account.

## December 26 rehearsal and recovery

The [build and restore receipt](stage.json) covers main 20590216c,
the 149-unit zone, native login self-test, binding checks, four workers
and an isolated registration. Desktop 0.8.1 (2026122601) precedes game
2026122602 with the 0.14.8-dev DLL and 133-site catalog. The disposable
upgrade retained 150 files, the base executable and settings. Close EQ
and the desktop fully, then use the existing starter and Play.

OVH uses the merged Compose model to derive a separate project named
nightcap-single. Use docker compose -p nightcap-single -f
/mnt/archive/nightcap-single/compose.json for its db-single and single
services. First check that /mnt/archive is mounted on its distinct disk.
Only the game network is external to this project. No host ports are published.
The game uses the verified Gilded Court image with read-only zone and start.py
mounts. Only maps are shared read-only. Quests, plugins, opcodes, logs,
cache, world secret and MariaDB files are independent. Never apply Single
Class SQL or quests to Nightcap. Limits are 1 GiB for the isolated database
and 2500 MiB for the game. Monitor host memory and both filesystems.

[seed.py](seed.py) reads schema and two routines, copies 111 content tables,
filters four tables and initializes a fresh market at zero. Check the pinned
source and target containers, private networks and stopped gameplay writers.
The one-shot seed stops on checksum drift. December 26 required
[coordinates.py](coordinates.py) for MariaDB text rounding on 161 grid
points, 209 dungeon spawns, one waypoint and one zone. Compare the exact
source and target before repair. Only repair an empty, unopened seed.
The verified comparison included 182 empty tables and 3,037,647 rows.
Do not replay a seed or uncertain write. Run python -B -m unittest test_seed
in this directory for safety, selection and rounding controls.

The independent nightcap-single-backup.timer runs daily at 09:35 UTC with
up to five minutes of jitter. [backup-single.sh](backup-single.sh) retains
14 complete private snapshot sets on the archive disk. Keep these files
private. This is local recovery only. Restore into an isolated empty
database and verify both hashes, schema, exact coordinate values and all
player receipts before any cutover. The rehearsal restored to a separate
private network and authenticated the world with no real accounts.
Keep the full release under /opt/nightcap/releases/single-class-20261226-v1
and single-class-pair-20261226-v1. No raw production player dump is a seed.
Production account privileges remain world-local. Review bans on both worlds.

## Live on OVH for QA

Main 88d8ac753 pairs PR 595 with the signed clients. See the [production
receipt](production.json) for the running hashes and timestamps. The regular
[Velious release](../../velious/release.md) completed first. Its new image,
12 workers, deployed registry and unchanged client channels were checked
again. All 111 original Single Class content checksums matched the seed.
Single Class keeps its tested Kunark rules and content. It has no task
9841. Never project the regular world's Velious unlock onto Single Class.

The desktop switched first, followed by game 2026122602. The two channels,
desktop, source archive and all 152 game assets passed 156 HTTPS checks.
After backing up only the registration tables, a single untrusted world
was added to the existing login authority. Both occupancy and gateway
connections were zero. The regular game, database, tunnel and web services
retained their identities and start times throughout this switch.

Single Class authenticated at 127.77.0.2, started four zones and UCS,
and rotated its independent market from epoch zero to one. Account and
character counts were zero immediately before opening. It has no login
listener. The gateway started at 23:07:33 UTC. An anonymous request to
/connect returned the expected HTTP 401 challenge with no-store caching.
This verifies transport access control. Native player login is still open.

Use E:/EQ_Local_Dev/artifacts/single-class-deploy-1226 for private operators
and logs. Use action.py verify for this pairing only. It checks the two
worlds, service identities, channels, backup timer and installed gateway.
Recheck the original and new world separately on future maintenance.
The regular Compose directory has a compose.override.yaml selecting the
dual gateway image by digest and SINGLE_GAME_TARGET=single. Always include
it if specifying explicit files. Do not replace it with the combined
compose.single.yaml template. Keep the separate project's external game
network and read-only maps. Future regular-world restarts also interrupt
shared login. Check both worlds and their connections before maintenance.

Preserve the registration and all earned state, including the new database,
during recovery. Retain the backup from 20261226T221029Z, SHA-256
3c8a3b753d7cd91c794da53b4b8602e5ffe5087acc7ddf2ce419dd2bac33f36b,
subject to the 14-set local retention policy. Use exact matching content
when recovering the 372 rounded coordinates. Never repeat the seed,
registration or a startup merely to check its result. Keep both signed
channels forward-only. Monitor disk headroom before backups and builds.
The first post-switch check found 1,595 MiB free on root and 5,404 MiB on
the archive. No original character or client data was migrated.

The [public AA guide](https://wiki.nightcapgame.org/multiclass.html#aa-paths)
and comparison pages cover the world choice and restrictions. The separate
static guide for regular-world Velious is outside this package. The live
catalog and Loot Finder read regular-world content only.

The area below records the original design. The separate Compose project,
memory limits, pinned image and read-only mounts above govern this OVH host.

## Original provisioning design for an empty host only

1. Recheck source, running images, active Compose files, overlay hashes,
   login listener binding, backup availability, free disk, CPU and memory
   on OVH. The additional limits total 2 GiB plus 4500 MiB with four workers
   initially. Prove headroom under load. Verify TCP 5998 from the private
   game network and native world registration. Keep the original login
   service and player access registry intact.
2. Prepare a new image using deploy/production/Dockerfile.game, a complete
   clean native build and the reviewed original runtime dependencies.
   Stage a separate data/single tree from matching content and scripts.
   Exclude private settings, logs, state, shared memory and user files.
   Generate the new secrets on Linux with configure.py --single --base
   private/eqemu_config.json --output private-single. Ensure the mounted
   file is readable only by the intended runtime user. Never commit it.
3. Add compose.single.yaml after the current production files. Set reviewed
   NIGHTCAP_SINGLE_IMAGE and NIGHTCAP_DUAL_GATEWAY_IMAGE. Render and verify
   the merged model first. Start only db-single with --no-deps. Seed schema,
   content, rules, procedures and custom migrations from a reviewed clean
   baseline. Compare against current Nightcap. Never restore a raw production
   dump into the new service. Verify no account, character, inventory,
   economy history or saved player rows. Apply enable.sql only to db-single
   with writers stopped. Verify the CHECK and unique key. Establish separate
   scheduled backups and verify restore before opening for play.
4. Register once from an isolated provisioning job running the new accounts.py
   against the original database on the original private database network.
   Mount the original eqemu_config.json in the working directory and mount
   private-single/eqemu_config.json read-only at /run/secrets/single-world.json
   only for that job. Use accounts.py single-world. Inspect the unique
   registration before and after. Never retry an uncertain write.
5. After signed client verification, update the gateway in a maintenance
   window and start only single with --no-deps. Verify all original services,
   public access control, world list, native login, worker health, content,
   backups and cross-world isolation. Check both cold start and reconnect.
   If anything fails, close new admissions and stop only single gracefully.
   Preserve its volume and registration for forward repair. Revert gateway
   using the prior image if required. Never use down -v or restore old player
   data. Recheck original login and gameplay after any rollback.

## Balance pass 2

Open [AA-Paths.html](AA-Paths.html) offline to compare the two orders, prices and class exclusions.
[The full table](classes.md) lists every borrowed line and its current Nightcap maximum.
The server uses the family ID, including where display names overlap. This is
a whitelist of class-specific lines. The 362 single-class families include
128 Specialization choices and 64 Affinity choices nested inside those 128.
The other 234 require that primary class. A character gets twelve extra
lines from two different classes. No rank is automatically purchased.

**Archetype recommendation.** Start with the primary class as the sole source
of the 131 shared families. Keep all 81 general or native families on their
existing gates. These groupings use actual masks, not the client tab labels.
An ordinary Warrior retains its Combat Fury chain. Rogue and Ranger paths
cannot add parallel chains or alter prerequisite waivers. A borrowed Cleric
does not add Healing Gift. Celestial Regeneration and Purify Soul need Healing
Gift III, so neither is on this list. Exquisite Benediction is an independent
way to offer some healing. Hand of Disruption requires Divine Stun II. Both
are in the Paladin Specialization. Weightless Steps and Selo's Enduring
Cadence each need the General AA Innate Run Speed V. The generator checks
every rank for unmet dependencies in both paths. No new waivers apply. If paths
underperform, test a single explicit shared prerequisite before allowing a
whole archetype. Keep old class eligibility and prices in the control group.

**Selection rationale.** Prioritize usable utility, temporary summons and
short tactical effects. Preserve class identity by withholding signature
emergencies, permanent pets, large critical multipliers, class-defining skill
chains and major resource conversions. Archery, throwing, illusion and spell
modifiers still depend on what the primary can actually use. The role and risk notes in
config/aa-paths.json are design judgments based on the catalog, rank effects
and local client descriptions. Check the actual effect on each primary.
In particular, validate temporary pets, weapon-based strikes, mounts,
teleports, elemental form stacking and AA effects at low levels. The number
of ranks alone cannot measure the strength of a single activation.

**Cost and encounter checks.** Specializations span 71-271 points, Affinities
30-147, with 103-386 across 240 ordered pairs. Prices exclude General
prerequisites. Costs reflect the native catalog. Test Warrior / Cleric / Rogue
(271 + 32 = 303) against Warrior / Rogue / Cleric (75 + 147 = 222) and the
Warrior-only control. Run both at 10, 50 and 100 points and again at full investment. Hold level, equipment and
consumables constant. Test a single target, three adds and a boss at low
level and at cap. Repeat on a caster and pet primary. Record median kill
time, health lost, recovery time and deaths over repeated pulls. Record
failed buttons and missing effects independently. Check that exchanging a
path cannot preserve exclusive passive bonuses. Watch for constant self-healing,
multiple crowd controls, large low-level damage and choices with no useful
effect. Tune individual lines before changing global prices or XP.

### First tests at full rank

| Primary / Specialization / Affinity | Interaction | Measure |
| --- | --- | --- |
| Warrior / Shadow Knight / Beastlord | Touch of the Cursed VI with Bestial Frenzy X | Swings, lifetaps and effective healing per minute with fast and slow weapons |
| Warrior / Cleric / Enchanter | Exquisite Benediction VIII with Eldritch Rune VIII | Absorbed damage, ward healing and incoming damage over repeated pulls |
| Warrior / Druid / Monk | Nature's Boon XI with Unflinching Resolve III | Stuns resisted, ward uptime and time spent recovering between packs |

Test the two paths separately by withholding purchases in the other slot.
If one combination trivializes an encounter, move or replace the offending
line and repeat at the same budget. Preserve full progression on retained
lines. Check a primary that cannot use a bow or cast illusions for choices
that deliver too little value.


## Verification and remaining player checks

The local Windows suite ran 54 checks. Its three database skips subsequently
passed against a network-disabled, temporary MariaDB with only the required
schemas, 12 study items and AA catalog. All 7 Linux startup tests, 20 dialogue
checks, Lua grant test, 240 planner pairs, 7,603,200 rank decisions and four
seed safety tests passed. Native verification included the restored private
server authenticating to an isolated login service with four zones, UCS,
native listener health, one market rotation and zero player accounts.
The rehearsal services and scratch copy were removed. The 152-file disposable
upgrade used actual protected-host downloads. The wiki package retains 967
paths, with 13 changed outputs and 16 Linux publisher checks passed.

For connected QA use the same ordinary login on each world. Check the existing
character list on Nightcap, then create a Warrior on Single Class. At the
East Commonlands Ancient Chronicler select Cleric and Rogue. Check eight and
four lines, spells, gear limits, AA costs and a granted ability. Zone to
Plane of Knowledge and check #classes. Replace one path, test refunds and
reconnect. Switch back and compare inventory, banks, AA state and chat.
The original Chronicler must still offer full multiclass. Repeat the
matched encounter checks above before accepting balance.

## Checks

Run python -B -X utf8 tools/aa_paths.py --check and node tools/tests/test_aa_paths_explorer.cjs.
Run test_aa_paths, test_aa_path_tiers and test_aa_paths_database from tools/tests using unittest.
Run perl tools/tests/test-aa-paths.pl and lua tools/tests/test_thj_aa_grants.lua.
Test ./internal/gametunnel and ./cmd/nightcap-gateway inside eq-launcher with go test.
Run python -B -m unittest test_single test_production inside deploy/production.
The zone fixtures use isolated engine doubles. Confirm a complete native build
and embedded Perl and Lua methods before use. Player acceptance is pending.
