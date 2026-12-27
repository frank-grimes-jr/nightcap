## December 27, 2026 - Gilded Court gallery live on both worlds

[Release and QA](economy/gilded-court/vault.md). Fully exit EQ and use Play
for game 2026122701. Click the chest at /loc -1780, -53 in East Commonlands.
Tessa is first on the left. Regular has 12 zone workers and Single Class
has four. Registration, admission, map sales, signed files and wiki verified.
Owner gameplay acceptance is open. Review system disk space before staging
another release. Post-activation free space was about 1.1 GiB on root.

## December 26, 2026 - Single Class live on OVH for QA

[Release and player route](ops/aa-paths/README.md). Restart the launcher
through the stable starter for desktop 0.8.1 and game 2026122602. Both
worlds share one login service. Nightcap keeps Velious and
12 zone workers. Single Class has four, an independent Kunark database
and AA paths. Server select, zoning, exchanges and balance need player QA.

## December 26, 2026 - Earned Velious live for QA

[The Road to Velious](velious/README.md) adds task 9841, paired spells
and stock, travel, Keepers, exploration and a separate shared Kael city.
Level 60 and completed 9840 remain prerequisites. The first four objectives
unlock public Phara Dar, followed by the Chronicler hail. The five-guardian
seal stays intact. No Raid completion is required. [Regular OVH](velious/release.md)
and the paired main revision are verified. All pre-existing NPC definitions
and ability tables matched. No client update. Public guide publication and
owner gameplay and balance QA remain open.

## December 26, 2026 - Tessa Farcoin live for owner QA

[OVH, signed game 2026122601 and sales](economy/treasure-maps/release.md)
verified. Tessa is the only paid specialist. Native visuals, hails,
combat balance, wallet persistence and claim recovery need a player pass.

## December 26, 2026 - Dock translocators live for QA

[OVH and wiki verification](ops/translocators-live.json) passed on
main 4ce3413fa. Four restored spawns and six numeric quests use the
existing Kunark release. All 15 native processes and five services
verified. No launcher or binary change. [Both round trips and player
access checks](ops/translocators.md#in-game-checks-still-required) remain open.

## December 23, 2026 - Seven Ascended abilities live on OVH

Main a7bcea967 reopened at 13:34:01 UTC. [Production verification](items/ascended-abilities/production.json)
matched the seven new effects, all 105 timings, 722 dungeon checks and
15 workers. Fully exit EverQuest and use Play for [game 2026122301](items/ascended-abilities/launcher.json).
[Wiki delivery](items/ascended-abilities/wiki.json) passed. The [13 multiclass
comparisons](items/ascended-abilities/balance.csv) support keeping the
tested values. [Connected player checks](items/ascended-abilities/README.md#in-game-checks-still-required)
remain open.

## December 23, 2026 - Ascended clicks live on OVH

Main 9740068a4 reopened at 11:40:17 UTC. [Production verification](items/ascended-clicks/production.json)
matched 72 updated and 33 held clicks, the complete item cache, 722
dungeon checks and all 15 workers. [Wiki delivery](items/ascended-clicks/wiki.json)
passed. The [item comparisons and in-game checks](items/ascended-clicks/README.md)
remain available for player QA. No connected acceptance is recorded.

## December 21, 2026 - Sale Satchel stack priority live on OVH

Both automatic loot paths fill ordinary stacks first. The inventory fixture
reproduced the previous split and passed with the fix. Merchant and Reliquary
checks passed. The isolated zone build matched the prior release before
linking the change. [OVH](ops/satchel-stacks-live.json) reopened at
01:03:46 UTC on December 22 after a stopped backup, 49 protected state
checks and verification of 15 workers. [Public guides](ops/satchel-stacks-wiki.json)
match b45489c65. No client update. [Owner checks](ops/sale-satchel.md#owner-checks)
remain open.

## December 21, 2026 - Trakanon’s Touch removed on OVH and LocalDev

[OVH release](qa/kunark/trakanon-banish-production.json) of main eaf4375a1
reopened at 16:06:09 UTC. Both level 65 Trakanons retain Blinding Fear,
Poison Breath and Deadly Lifetap. The Fabled encounter keeps its banish.
Verified the stopped backup, all 15 workers and 49 protected state groups.
No client update. [Owner pull checks](qa/kunark/trakanon-banish.md#owner-in-game-checks)
and public wiki publication remain open.

## December 21, 2026 - Cultural armor stat tuning live on OVH

[Production receipt](items/cultural-tuning/production.json) for main
9716349cf verified. The empty-realm rollout reopened at 13:40:23 UTC.
The stopped backup, protected state, item cache and all 15 workers
passed. Recapture confirmed 279 item edits, 168 active drop paths and 944
craftable items. The paired zone includes the three conditional robe bonuses.
No recipe, client or LocalDev change. [Owner QA](items/cultural-tuning/README.md)
and publication of the staged guide remain open.

## December 21, 2026 - Cultural crafting access and chest sockets live on OVH

[Production verification](items/cultural-access/production.json) for main
ec7b097e0 passed. Admissions reopened at 13:03:11 UTC. The realm was
empty. A verified stopped backup preceded 14 new recipes, 99 entries and
41 additional trophy sockets. The cache matched all 41 expected byte
changes. All 15 workers and 49 protected groups passed verification.
Independent recapture found 1,041 final recipes with complete routes to
944 outputs. No new binary, client or LocalDev rollout. [Owner QA](items/cultural-access/README.md)
and publication of the staged player guide remain open.

## December 21, 2026 - Cultural armor progression live on OVH

[Production verification](items/cultural-sets/production.json) for main
9b1f719e7 passed. Admissions reopened at 11:29:48 UTC. The release started
with zero players, a verified stopped backup and a matched item cache.
All 15 workers and all 49 protected groups passed checks. The independent
recapture confirmed 944 Ascended changes and unchanged Normal items and recipes.
[Player checks](items/cultural-sets/README.md) and publication of the new
progression guide remain open. No LocalDev rollout or client changes.

## December 21, 2026 - Ascended cultural armor live on OVH

The [reviewed recipe list, rehearsal and player QA](releases/cultural-armor-20261221/README.md)
cover 944 finished armor pieces. [Production verification](releases/cultural-armor-20261221/production.json)
for f8b3eb49a passed with a verified backup and uninterrupted game workers.
Recipe 27826 awards 623414. Owner in-game acceptance and public wiki publication
remain open. The guides are staged. No LocalDev rollout or client update.

## December 20, 2026 - Prismatic Dragonstones, Type 7 gems and chest trophies live on OVH

[Production checks](items/type7-drops/production.json) and [public wiki checks](items/type7-drops/publication.json)
passed for main 5b94f688a. See [balance and exact player QA](items/type7-drops/dragonstones.md).
The six original Peak dragons and ancient racnar have a 1.5% chance of a
level 60 Dragonstone. Other original residents have 0.5%. This replaces
one quarter of general gem successes in the Peak. The separate 20% dragon
chest trophy chance remains. All 25 Classic and Kunark trophy families can
train to Ascended. No client patch. Reconnect for testing. Player acceptance
and LocalDev rollout remain separate. The map and NPC workbench merges are
local tools. The November sorting receipt covers an existing deployment.

## December 20, 2026 - Prismatic guide published

[Prismatic scales](https://wiki.nightcapgame.org/tradeskills.html#prismatic)
now covers Classic and Kunark sources, gems and merchants. Production recipes
96920–96922 are enabled. The [verification](ops/prismatic-scales/README.md)
covers content, deployed scripts and native rolls. Player loot and combine checks
remain open. [Public checks](ops/prismatic-scales/publication.json) passed for
674 routes and 18 private exclusions. No client or game restart.

## December 20, 2026 - Historical source review and expanded Changes published

The [public guide](https://wiki.nightcapgame.org/changes.html) has 211
comparisons in 21 categories. `20261220-history-v1` closes the October 24
source backlog and supersedes the first Changes release. All 606 pages with
topic indexes now use a closed disclosure above the article. [Review and
maintenance](ops/wiki-history.md) · [Publication checks](ops/wiki-history.json).
No browser or in-game acceptance is implied.

## December 20, 2026 - First Changes guide published

[Changes](https://wiki.nightcapgame.org/changes.html) and its linked guide
updates shipped in `20261220-changes-v1`. The wiki includes the
[Kunark Archaeologist](https://wiki.nightcapgame.org/kunark-archaeologist.html)
walkthroughs and ten reward pages. [Verification](ops/wiki-changes.json)
covers every public file, private paths and rollback. [Release](ops/wiki-changes.md).

## December 20, 2026 - Kunark Archaeologist live on OVH for player testing

Main 75767aa02 matches the test bundle for ten quests. OVH passed
[production verification](quests/kunark-archaeologist/production.json)
after the backup, migration and restart. All twelve zones and the
gateway are running. Reconnect with the current launcher client.
The [in-game checklist](quests/kunark-archaeologist/README.md)
covers hails, combines, hand-ins, announcements and the suffix.
In-game acceptance and balance review remain open. The [guide](quests/kunark-archaeologist/wiki.md)
was subsequently published with Changes.

## December 19, 2026 - Fiery Defender edge coverage live on OVH

Main `6ff8da858` and signed game 2026121906 deliver paired flames in
both grips. The isolated upgrade and all 151 public downloads verified.
No server restart was needed. Fully exit EQ and select Play. In-game
brightness, coverage and owner acceptance remain open for standard and
Ascended Defender. [Checks and QA](items/fiery-defender-flame-edges.md).

## December 19, 2026 - Packwell's Reliquary live on OVH

Main b9bf17e69 and signed game 2026121905 add Packwell's 40-slot bag,
Clickies, the Collector's Journal and two Relic Hunts. Exit EQ fully and
press Play. Visit Bartholomew Packwell in the East Commonlands tunnel.
The Reliquary stays manual even in slot one. Sale Satchel loot still works.
All 43 protected checks, 12 zones, 324,815 prior cache records and 151
public client files verified. [Live receipt](ops/packwell-reliquary-live.json).
The [public bag guide](https://wiki.nightcapgame.org/equipment.html#reliquary)
covers both Packwell bags. [Publication checks](ops/packwell-reliquary-wiki.json)
passed. [In-game QA](ops/packwell-reliquary.md) remains open.

## December 19, 2026 - Sale Satchel loot collection live on OVH

Item 900629 reduces contents weight by 100% in all positions. Place it
first to collect NPC loot automatically before normal inventory. Other
positions remain manual. Review the contents before you confirm Sell All.
Automated QA passed. Main a55c4a7ee deployed the updated zone
and item definition. All 42 protected checks, the expected single-byte
cache change and 12 zone workers verified. Logins reopened. No client
patch. In-game acceptance remains open. [Live receipt](ops/satchel-loot-live.json).
[Checks and recovery](ops/sale-satchel.md).

## December 19, 2026 - White wings and open Dawn helm live on OVH

Signed game release 2026121904 from main 0e24e7a6a restores the visible
Classic face, gold arches and white feathers on 24 models. All 151 public
files verified. Only the two character archives changed. Palwar still has
990500 equipped. Camil uses material 90. Quit EQ fully and select Play.
No server restart for this change. Wear QA and guide publication are open.
[Verification and wear checks](helmets/dawn-white-wings.md).

## December 19, 2026 - Commonlands traders live on OVH

Main 8dba60cb3 pairs world, zone, two plugins and new market routines.
Ten sellers and six buyers refresh every three hours and at world startup.
Classic offers cost less. Unlock Kunark on each character for a second
offer. Auctions and resident dialogue rotate. Old quotes expire.
No client update. The stopped backup, 40 protected checks, all 32 offers
and 12 zone workers verified. Login reopened at 17:51:06 UTC.
[Player checks and recovery](economy/tunnel-market.md) · [Live receipt](economy/tunnel-market-live.json).
In-game QA, natural rollover and guide publication remain open.

## December 19, 2026 - Winged Helm of the Dawn live on OVH

Signed game release 2026121903 from main fb0ba950d adds a closed silver
mask and lowers the wings by 52.6% above the brow on all 24 Classic fits.
Verified all 151 public files. Only the two character archives changed.
The equipped Ascended helm, click effect and Camil's material 90 remain
intact. Fully exit EQ and select Play. No server restart. Native wear
checks and public guide publication remain open.
[Release evidence and wear checks](helmets/dawn-mask.md).

## December 19, 2026 - Ascended Vigil helm

Camil's one-time Paladin reward 990500 gains Ascended stats, armor
sockets and equipped Superior Healing at level 50 in any Paladin slot.
Keep each existing copy and receipt. Pair the zone with the item migration
and a fresh cache. No client patch. See the [release and in-game checks](quests/camil-chapterhouse/ascended.md).
Live on OVH at bfffdbdfe with all 12 zones verified. The existing equipped
helm and receipt are intact. Owner in-game QA and wiki publication remain open.

## December 19, 2026 - Kunark dragon loot live on OVH

Main 429d43c4b adds 43 weighted entries, limits duplicate quest drops,
accepts all four Impure Hearts and matches regular Trakanon across Sebilis.
The zone build and SQL are live. Zero players at maintenance. The stopped
backup, 32 protected checks and all 12 zone workers passed verification.
Use fresh spawns. No client update. [Release and live QA](items/kunark-dragon-loot/README.md).
Owner testing and public wiki publication remain open.

## December 19, 2026 - Fiery Defender flames live for visual QA

Game patch 2026121901 adds the equipment archive. The desktop channel stays
at 2026121705. An isolated production upgrade verified all 151 files and
preserved player settings. No service restart. Fully close EQ and use the
regular launcher's Play button. Native visual QA and the private wiki guide
remain open. [Verification and rollback](items/fiery-defender-flames.md).

## December 18, 2026 - Thought Destroyer live in Plane of Hate Grind

Main ad4c9d1a2 adds Thought Destroyer southeast of the ashenbone drake for Fiery Defender.
Each kill at this optional camp drops one quest breastplate. Owner resets
preserve the 12-hour timer with 36 minutes of variation either way. The
source now matches the deployed 223-point catalog and all 47 timer mappings.
Raid, public Hate and all four objectives are unchanged. Zone build only.
[Checks and manual QA](dungeons/hate-grind/README.md). The full backup passed
verification. The release preserved one unexpired Grind run and all 29
protected state checks passed. Admissions reopened with all 15 workers stable. [Release record](dungeons/hate-grind/production.json).
In-game acceptance and guide publication are pending.

## December 18, 2026 - Public Hole and Fiery Defender live on OVH

Main fc44d13db deployed with paired quests, migrations and native zone.
The gateway reopened after stable process checks, a normal market refresh
and verification of protected player, encounter and dungeon state. See
[release evidence](quests/kunark-hole/production.json), [population and
balance](quests/kunark-hole/README.md) and [Paladin checks](quests/fiery-defender/README.md).
Manual play, combat balance, guide publication and optional map distribution
remain open. LocalDev was unchanged.

## December 18, 2026 - Kunark tunnel travel live for testing

OVH runs the seven travel scripts from 2443ad8e8. All twelve zone workers
acknowledged the quest reload. No service restart or client download.
[Player checks](ops/kunark-travel.md) remain open. The travel guide is
staged privately. This deployment excludes Reliquary and Fiery Defender.

## December 17, 2026 - Nightcap Recall live for QA

The free rank loads per character, including first login and zone transfers.
Players place the hotkey themselves. OVH runs the paired zone and quest.
The signed game and desktop channels both serve 2026121705. The public
guide is 20261217-recall-v1. Fresh accounts, existing hotbars, relog,
zoning and refunds still need [in-game verification](ops/recall/README.md).

## December 17, 2026 - Multiclass Safe Fall (signed game 2026121702 published)

The RoF2 landing check skipped damage reduction and skill practice when
only an extra class granted Safe Fall. Check the trained skill and the held
class cap at the current level. Keep native damage, bonuses and server
skill-up rolls. No character or server changes. Verified all 150 public
files and the signature. Fully exit EQ and press Play. Player QA remains open.
See [the DEV evidence and in-game checks](ops/safe-fall/README.md).

## December 17, 2026 - Sale Satchel live for QA

Production now restricts Sell All and #sellall to the manually filled
200-slot Sale Satchel. Packwell offers it in East Commonlands. The new
30-second prompt shows physical units, sold and retained slots and exact
coin. Food, drink, spell components and casting focus items stay put.

Verified supervised startup, existing item records, player state, signed
game 2026121704 and public wiki 20261217-sale-satchel-v1. Manual merchant,
slot 200 and relog checks remain open. See [player checks](ops/sale-satchel.md)
and [release evidence](ops/sale-satchel-live.json).

## December 17, 2026 - Matron Restora live for QA

Replace competing HP/AC casts with one line. Guard joins at 50. At 60,
the Kunark release and this character's final Road to Kunark credit unlock
Natureskin and Armor of Faith. Protect higher mana ranks and retain class
regeneration upgrades. OVH loaded both 05cf6464a quests without a restart.
Verified 12 quest reload acknowledgments and the public wiki release
20261217-restora-v1. Player hails and encounter balance remain open.
See [balance evidence and in-game checks](ops/restora/README.md).

## December 17, 2026 - Kunark expeditions and exploration (live)

Ten earned dungeons, 20 journals and 26 public attunements. The original
Explorer catalog remains separate. See docs/ops/kunark-expeditions.md.

## December 17, 2026 - Earned Kunark tunnel stock (live)

Append the 210 reviewed merchant assignments to their class lists. Listing
and purchase require personal Kunark access. See docs/ops/kunark-tunnel.md.

## December 17, 2026 - Legacy Instance Keeper recovery (live)

An existing private allocation could hide Raid and Grind and create another
untracked instance on reset. Managed Keepers now offer a confirmed departure
and mode selection. See docs/ops/kunark-keepers.md for verification.

## December 17, 2026 - Kunark in the patcher

Published signed game channel 2026121701. Latest update covers The Road to
Kunark, boss credit, the final hail and restored keeper access. Notes only.
See docs/releases/kunark-patcher-20261217/ for verification and recovery.

## December 17, 2026 - Instance Keepers after Kunark (live)

Restore managed run creation on Classic and Kunark servers. The old Classic-only
check paused new Hate, Kael and Chapterhouse runs and could send other keepers
through legacy handling. Admission and existing allocations are unchanged.
See docs/ops/kunark-keepers.md for checks and player acceptance.

## December 16, 2026 - Signed client startup and recovery policy

## December 17, 2026 - Earned Kunark live for owner QA

The owner requested earned access for all characters and will perform
in-game QA. Production now runs Kunark 1/60 with task 9840 required per
character. The original 1,308 spell IDs, 2,112 AA ranks and Classic
arrival merchants remain intact. Keep production at 12 zone workers.
GitHub dev, test and main reached 877dee66b before installation. The
server reopened with all seven saved-state checks unchanged. See
docs/qa/kunark/release.md for deployment and outstanding owner QA.


[Private signed entry](qa/kunark/signed-entry.md) verified release 2026121201
and the level-50 non-GM starting state. Authenticated play remains open.
Use closed maintenance and forward recovery after Kunark rewards exist.
No global activation, gameplay or public wiki change.

## December 16, 2026 - Earned Kunark access and rollback

[Private progression and recovery](qa/kunark/earned-run.md) verifies all four
kill credits and the final hail. Use cold_install.py including combat
after pacing. The earlier nine-stage check omitted it. Classic recovery
preserved earned progress. Block content removal on occupied Kunark
sockets and new rewards. A separate level-60 character opened both VP
doors after five guardian kills with retries. Closed maintenance retained
the occupied socket. Global release remains closed.

## December 16, 2026 - Fresh Classic migration and rollback

[Isolated content rehearsal](qa/kunark/clean.md) handles two saved VP
values, six unset focuses and 237 lower starting stat lines. All 324
gear targets and 30 restored and replayed table checksums matched.
No live changes, player acceptance, client update or public wiki impact.

## December 16, 2026 - Isolated Kunark release rehearsal

[Integrated candidate](qa/kunark/rehearsal.md) reconciles the main release,
checks the class manifest and fixes disconnects on undyed Kunark epic
exchanges. Rebuild the zone with the matched stack. No client change.
All 16 epic journals were accepted. The four-element hand-in and 17
exchanges passed with staged items. Production saved VP conditions
need paired migration and rollback. Global unlock remains closed.
No shared gameplay or public wiki release.

## December 16, 2026 - Kunark private release rehearsal

[VP gear and resurrection tests](qa/kunark/summit.md) cover 1,980 pulls
and two connected Cleric item variants. Ten Ascended pieces with
Trakanon's trophy won 59 of 60 direct pulls on Warrior/Cleric/Monk.
The global release policy remains closed. No public wiki impact.

## December 16, 2026 - Private Kunark sustain and recovery

[Six-dragon recovery trials](qa/kunark/recovery.md) add native Drain Soul
healing measurements and test 1,200 fights across two seed sets. The
95% HP trigger reduced wasted healing. Low-mana wins did not repeat.
No shared gameplay or public wiki change.

## December 16, 2026 - Private Kunark extended fights and class abilities

[Combat windows](qa/kunark/windows.md) covers 720 native fights, fixes private
healing attribution and adds explicit extended trial validation. Four of
five timeouts became victories. No gameplay change or wiki publication.

## December 16, 2026 - Kunark QA agent team

Invoke $nightcap-kunark-qa to coordinate equipment, AA, combat and encounter
analysis followed by independent regression review. The director owns edits
and scratch operations. Profiles live under tools/skills/nightcap-kunark-qa/profiles.
Run tools/tests/test_kunark_workflow.py to check routing and recovery.
Internal workflow only. No server reload, client change or public wiki impact.

## December 16, 2026 - Repeatable private Kunark QA

The [Kunark QA skill](../tools/skills/nightcap-kunark-qa/SKILL.md) audits recorded
studies and private snapshots, plans six-dragon trials and resumes interrupted
batches by input hash. Run tools/tests/test_kunark_workflow.py for recovery
and matrix checks. The native callback requires the matching private probe.
Internal tooling only. No reload, client pairing or player wiki impact.

## December 16, 2026 - Private Kunark input timing and class comparison

[Pre-VP study](qa/kunark/timing.md) separates idle checks from attempted
actions in the private controller. Tested all eight Exalted configurations,
silence rescue, fire resistance and five matched foundations across 1,920
native fights. No player-facing change or deployment.

## December 16, 2026 - Private Kunark progression and timing trials

[Six-dragon study](qa/kunark/step.md) corrects Shaman slow scheduling in
the QA controller. 1,410 native fights and 280 replay comparisons support
retaining earned bonuses. No gameplay changes or wiki release.

## December 16, 2026 - Private Kunark equipment and ability controls

[Scaling study](qa/kunark/scale.md) isolates earned bonuses and fixes the
private controller's Warrior rescue coverage with Rogue openers. Across
1,500 fights, identical upgraded kits won 3/120 with piece count suppressed
and 21/120 with the normal bonuses. No shared gameplay or wiki release.

## December 16, 2026 - Pre-VP equipment and defense tests

[Isolated entry study](qa/kunark/entry.md) adds native non-Warrior defensive
options to the test controller. Checked gear routes, resist tradeoffs,
caster reserves and 1,800 to 3,402 spent AA over 1,770 fights. Target
Silverwing first. Xygoz and Nexona remain unbeaten. No shared gameplay,
boss, era, client or wiki release.

## December 16, 2026 - Kunark controller and mixed AA retest

[Private retest](qa/kunark/pressure.md) corrects heal affordability, instant
breath handling, Backstab input timing and mixed Monk action and AA
priorities. 1,560 fights. Earlier healing and lifting the mixed exclusion
did not improve wins. Hold combat tuning. No shared or client changes.

## December 16, 2026 - Private Kunark raid scaling candidate

[Monk benchmark and six-dragon retest](qa/kunark/candidate.md) covers earned
melee, caster, pet and emergency healing bonuses for builds without Monk.
All 330 controls matched. The other 1,410 trials gained 34 Silverwing wins
and no wins elsewhere. Hold for further QA. Scratch data restored and
workers stopped. Zone rebuild required. No client change, shared release,
global unlock or public wiki update.

## December 16, 2026 - Kunark role equipment and AA audit

[Private combat diagnostics](qa/kunark/roles.md) correct incomplete AA
candidates and Divine Light accounting, isolate Monk and Rogue ranks,
and compare class gear and healing under pressure. No shared gameplay
change, era unlock, client pairing or public wiki change.

## December 15, 2026 · Matched Kunark combat trials

[Matched plans and results](qa/kunark/matched.md) compare nine trios in the
same pre-VP gear, legal AA purchase orders and paced combat. Corrected
Servant of Bones preparation in the private probe and measured Xygoz
silence and Nexona acid. No shared release, client or public wiki change.

## December 15, 2026 · Private Kunark class armor and combat

[Gear and combat trials](qa/kunark/ladder.md) cover guarded stock armor and
jewelry adjustments, AA prerequisite order, resistance debuffs, pets and
skill pacing. Scratch database only. Rebuild the item cache after a change
and refresh zones. No shared unlock, client pairing or public wiki change.

## December 15, 2026 · Kunark gear acquisition and combat

[Acquisition retest](qa/kunark/obtainable.md) validates spell access, traced
stock drops, all five resistances and complete DoT windows. Rehearsed a
four-row armor classification fix for Donal's Vambraces. Isolated QA only.
No gameplay deployment, shared unlock, client change or public wiki impact.

## December 15, 2026 · Paced VP trials and resistance checks

[Six-dragon retest](qa/kunark/paced.md) shares a decision interval across
abilities and skips blocked casts during silence. Audited four reward
tiers and measured paid mana and effective healing in private QA.
No gameplay, client, shared unlock, deployment or player-facing wiki changes.

## December 15, 2026 · Saved grip and VP combat corrections

[Corrected trials](qa/kunark/followup.md) replace the earlier worn result with
16/30. The QA loader honors saved one-handed grip and rejects unsupported
offhands. Retested 89 legal plans across six dragons. No gameplay changes,
global unlock, client update, deployment or player-facing wiki impact.

## December 15, 2026 · Private Kunark six-dragon trials

[Paired results](qa/kunark/paired.md) cover 119 plans, 3,570 fights and 55 practice controls.
Corrected QA equipment, Monk selection and ranged positioning. Separated duplicate
damage focus sources. No gameplay or release changes. Connected QA is open.

## December 15, 2026 · Private Kunark armor

[Armor tests and rollback](qa/kunark/continuity.md) cover 304 private item definitions with type 22
sockets, including 44 with new effects. Rebuilt and verified the private cache.
No shared release, client patch, boss or class changes. Player acceptance is open.

## December 14, 2026 · Private Kunark combat and cures

[Combined trials](qa/kunark/combined.md) cover gear-based raid mana, spell and melee scaling,
elemental pets and one-counter cure assistance. The private zone uses the same
client and caches. Across 234 trials, only Monk and Necromancer variants killed
Nexona. No boss changes or shared release. Manual QA remains open.

## December 14, 2026 · Private Kunark raid trials

[Combat results and rollback](qa/kunark/raid-balance.md) cover the private zone update for
stun stacking, emergency Remedy and discipline damage. Four dragons fell across
72 extended trials after 360 matched fights. Nexona and Hoshkar remain open.
No encounter edits or shared release. Saved VP login passed. Player QA pending.

## December 14, 2026 · Private Kunark sustain

[Private trial results](qa/kunark/sustain.md) cover a zone-only change. Up to five
reviewed upgrades improve combat mana, gem Channeling and Defensive or Evasive
reuse while on a stock Kunark raid hate list. No new AA ranks or shared changes.
Wizard Lure interruptions improved. Superior Healing did not. Player QA pending.

## December 14, 2026 · Private Kunark combat

[Combat pass](qa/kunark/combat.md) supersedes the earlier equipment and encounter baseline.
Upgraded 122 stock families, tuned six original Peak dragons and eight Kunark
elementals. Rebuild the item cache after applying or reversing. Private QA
login and 780 native trials completed. Only Silverwing fell in Peak. Player
acceptance pending. Shared Classic and custom content unchanged.


## December 14, 2026 · Private Kunark encounters

[Encounter changes and spell review](qa/kunark/pacing.md) pair the zone binary, Peak door script and guarded timers and Echo weights. Trophy odds are now 20% per eligible fresh boss. Dedicated quest pools yield one item. Boss stats and shared Classic remain unchanged. Physical door and combat QA remain open.


## December 14, 2026 · Private Kunark earned rewards

[Private installation and QA](qa/kunark/earned.md) covers Ascended Iksar armor and chain rewards, Foob, the pauldron route, Crescent wraps, dungeon stat floors and scoped Brood faction gains. Pair the 14 scripts, guarded SQL and cache rebuild. Connected hand-ins remain pending. Shared Classic stays at expansion 0.


## December 13, 2026 · Private Kunark armor and keyless travel

[Installed QA changes](qa/kunark/progression.md) supersede the original Peak key checks. Improved 476 definitions across class armor and pre-Peak rewards. Pair the guarded progression migration, both player scripts and rebuilt item cache. Shared Classic remains locked at expansion 0. Keyless traversal and equipment acceptance are pending.

## December 13, 2026 · Original Peak and Kunark progression

[Private QA result](qa/kunark/original-peak.md) supersedes the initial Peak defaults. Restored the original encounter set on the isolated realm, accepted Ganak’s key on Skyfire door 135 during Kunark, added 45 focus or worn families and nine LORE chest trophies. Native headers, cache, quest and both private SQL migrations must travel together. Shared Classic, global locks and custom content stay unchanged. Epic and combat QA remain paused in the backlog.

## December 13, 2026 · Private Kunark QA and equipment review

[Local realm](qa/kunark/README.md) separates test characters from both shared servers. The diagnostic build pairs the test overlay with the retained Plane of Hate spawn mapping. The [equipment audit](qa/kunark/equipment.md) separates newer Veeshan’s Peak drops from the rest of the progression. No equipment changes, global unlock, production deployment or public wiki release.

## December 13, 2026 · Epic test branch and resurrection replies

The first three epic fixes reached Git test at a11657b7e. [Response QA](quests/kunark-epics/resurrection.md#response-qa) found two more issues. The follow-up preserves integer XP and ignores stale replies before completion. This affects all percentage resurrections. Classic stays locked at level 50 on both shared targets. No runtime deployment or connected acceptance.

## December 13, 2026 · Kunark Epic 1.0 candidate

[Combined epic QA](quests/kunark-epics/resurrection.md) passed all three reported blocker checks in isolation. Corpse flags now default to false on direct construction. The database loader already restored them correctly. No shared unlock or deployment. Connected player acceptance remains open.

Git test candidate with direct Ascended quest rewards, free held-class exchanges, 16 completion journals and temporary Beastlord and Berserker routes. Keep Kunark locked. Use a shared nonzero step for Ranger and Beastlord so either reward can count first. All 16 completion definitions and 276 native diagnostic encounters checked. No balance retuning. Pair the native zone, quest scripts, guarded migration and rebuilt cache. No shared install or in-game acceptance. [Tests and QA](quests/kunark-epics/README.md).

## December 12, 2026 · Native skill progression on test

Require a positive skill cap for training, isolate class maxima across reloads and apply post-50 melee tables and Frenzy floors by held class. Classic remains locked. No data migration or server installation. [Evidence and QA](spells/kunark/skills.md).

## December 12, 2026 · Kunark class permissions on test

Stage 361 class assignments across all 16 classes and 12 additional Beastlord or Berserker rewards on specific public spawns. Preserve Classic access, custom content and global release lock. Native fixtures and isolated compilation passed. No runtime deployment or in-game acceptance. [Scope and QA](spells/kunark/README.md).

## December 12, 2026 · Twin Grip Backstab live on production

RoF2 could silently block Backstab when Rogue was a secondary class or when Primary held a two-hander. The normal button now accepts a trained Rogue with a Twin Grip pair. Two-handed piercing grants +40% to base and minimum damage, one-handed piercing grants +25%, and Twin Grip slashing and blunt retain the 25% penalty. Shared reuse and frontal AA requirements still apply.

Fully exit EverQuest and press **Play** for signed update 2026121201. The paired production zone, 12 workers, player state, progression, item and spell caches and all 150 hosted files passed verification. No SQL or AA repurchase. LocalDev was unchanged. In-game acceptance and public wiki publication remain open. [Deployment](releases/berserker-twin-grip/backstab/README.md) · [Player checks](combat/berserker-twin-grip/README.md#backstab-button)

## December 12, 2026 - Dungeon augment slots live on both servers

Add visible Classic sockets to 390 equippable dungeon rewards across all qualities, preserving item IDs, graphics, stats and player rows. Six armor positions accept hunt augments. Bags remain unchanged. The item cache and matching zone contract must ship together. Temporary SQL replay and inverse, 41 dungeon tests, the native insert/swap check and five stat tests pass. LocalDev and production independently verified after empty-server maintenance. The release retains personal progression. Owner in-game checks and public wiki publication remain pending. [Scope and QA](dungeons/sockets-20261209/README.md).

## December 12, 2026 - The Road to Kunark is live for QA

Level 50 characters can accept the progression quest from the Ancient Chronicler
in East Commonlands. Defeat Nagafen, Vox, public Master Yael and either Innoruuk
or Cazic-Thule after accepting, then return and hail. The Quest window tracks
progress. Completion earns personal eligibility when Kunark releases. Classic
remains capped at 50. LocalDev and production passed independent checks with
12 workers each. No client update is required. Player acceptance and public wiki
publication remain open. [Release evidence and QA](quests/personal-era/release-status.md).

## December 9, 2026 - Dungeon reward graphics live on production

Updated 228 shared definitions for existing copies and future drops. The 100 visible armor pieces now use plate, leather or robe materials and matching icons. Corrected 60 accessory icons and 68 held designs. Stats, eligibility, augments and inventory rows are unchanged. Main, LocalDev and production have the matching graphics contract. Both installations passed independent checks on all 12 zone workers. Fully restart RoF2 to refresh cached item definitions. Owner visual QA and public wiki publication remain open. [Evidence and in-game checks](dungeons/appearance-20261208/README.md).

## December 7, 2026 - Personal expansion progression candidate

The Road to Kunark tracks Nagafen, Vox, Yael and either Innoruuk or Cazic-Thule,
then a return to the Ancient Chronicler, in the Quest window. Persisted completion
controls personal zones, cap, normal spells and curated AAs under the server era.
Preserve current Classic permissions, early spell storage, earned XP and custom
content. Unknown future release manifests fail closed. Source, native excerpt and
isolated SQL checks and independently reviewed shipping-build validation pass. No
progression runtime installation is claimed. Main promotion is complete for
owner-authorized live QA; successor installation remains pending.
[Contract and exact in-game QA](quests/personal-era/README.md).

Build provenance also identified a pre-existing AA parity difference: the retained
LocalDev object contains an older1,845-rank allowlist, while the production policy
contains2,112. This scoped release preserves the LocalDev baseline; parity review
is separate pending work, not a reason to silently change ranks or custom behavior.

## December 7, 2026 - Master Yael restored on production

Restore one public Hole encounter for existing NPC39138, retaining its six
ordinary loot entries, quality scaling and separate Underfoot Sliver award.
A scoped native guard excludes Yael from every nonzero Hole instance, preserving
Irslak and existing custom progression. Spawn eras0-5 preserve the later Guardian;
respawn matches current Nagafen/Vox. Guarded SQL and native lifecycle tests pass;
LocalDev/test v3 and production v1 installation passed independent twelve-worker
verification. Main promotion is complete; owner-visible QA remains open. No
loot/item/spell/stat or cache/client changes. The expansion achievement is separate.
[Scope, validation and exact QA](quests/master-yael/README.md).

## December 6, 2026 - Broad all-class spell acquisition audit

Verified 1,747 existing class/item acquisition paths across all sixteen classes
on fresh LocalDev and production data. Accounted for all 78 previous review
flags, including nonhub discipline routes, aliases and triggered/item/AA effects.
No confirmed Classic acquisition defect justified changing gameplay. Unproven
heal scrolls, class extensions and custom spell definitions remain explicit.
Fixed audit capture coverage of competing nonmerchant spawn entries and added
an era-aware, fail-closed verifier; 20 focused regression tests pass. No SQL,
binary, client, stock, strength or expansion changes; no server install/restart.
Manual purchase/scribing and previous public wiki work remain unaccepted.
[Full audit, evidence and exact QA](spells/acquisition-20261206/README.md).

## December 6, 2026 - Direct-heal melee protection deployed

Implemented the confirmed THJ interruption difference across eligible stock
spell-gem direct heals. Ordinary melee hits and the failed-stun bash fallback
no longer disrupt those casts while the existing THJ behavior rule is enabled.
Actual stun, movement, ranged attacks, custom spells and non-gem delivery retain
their existing paths. Greater Healing strength, costs, focus/sympathetic healing
and expansion unlocks are unchanged. Source regressions, paired native casting
checks on current caches and guarded release-operator tests pass. Main is merged,
and both runtimes independently verify twelve workers and preserved data/client
state. No new spells, scrolls or client download. Owner QA/public wiki pending.
[Behavior, evidence and exact player checks](combat/direct-heal-channeling/README.md).

## December 6, 2026 · THJ spell availability audit

Reviewed all sixteen archived class lists against fresh LocalDev and production
public spell/acquisition captures. Twenty-two fast direct-heal class/spell pairs
have valid existing Classic class-vendor paths. No confirmed expansion-safe
fast-heal acquisition fix emerged; no gameplay or server deployment is made.
Six slower priest-heal scrolls and their unlock evidence remain under review.
The separate THJ ordinary-melee heal-interruption difference is documented,
not changed. Greater Healing, custom content and existing expansion gates stay.
[Audit, evidence and player checks](spells/thj-availability-20261206/README.md).

## December 6, 2026 · Four-stat rounding correction deployed

Main PR 552 and production deployment are complete. Independently verified all
12 zone workers, 207,225 corrected definitions and 117,574 untouched definitions.
Only HP, mana, Healing Amount and Spell Damage remain rounded on augments and
verified upgraded gear. AC, ordinary attributes and heroics restore exact saved
pre-rounding values; Normal items restore their original values. Earlier tuning,
item identities, player state, AA catalogs and Greater Healing remain preserved.
The deployed build retains Twin Grip Dual Wield/animations and signed client
2026120602. Existing worn/stored items use corrected definitions after relog;
this correction requires no client download. Gameplay acceptance and public wiki
publication remain open.
[Verification and player checks](items/stat-rounding-scope-20261206/README.md).

## December 6, 2026 · Narrow rounding correction verified on LocalDev/test

Only HP, mana, Healing Amount and Spell Damage round on augments and verified
upgraded gear. AC, ordinary attributes and heroics restore exact pre-rounding
values; Normal equipment restores all original values, preserving earlier tuning.
LocalDev installation and independent post-open verification passed for 207,225
corrections with 117,573 definitions unchanged. Existing equipped/stored copies
use these definitions without inventory replacement. Source merged through dev
and test; owner gameplay QA remains open. Main and production are not promoted
by this correction. Never replay the blanket migration.
[Evidence and exact player checks](items/stat-rounding-scope-20261206/README.md).

## December 6, 2026 · Automatic Dual Wield for Twin Grip deployed

OVH reopened on gameplay commit feb854323 with 12 verified zone workers. Twin Grip now uses the Monk Dual Wield cap for the current level or a higher effective skill while two eligible weapons are equipped. Each arm uses its own animation. Both weapons keep their two-handed combat skills. Saved training, AA ownership and the existing gear and spell caches are unchanged. Fully exit EverQuest and press **Play** for the updated description in signed game release 2026120602. All 150 public assets passed verification. In-game animation and balance checks remain open. [Release verification](releases/berserker-twin-grip/dual-wield/README.md) · [Player checks](combat/berserker-twin-grip/README.md#player-checks-for-this-change)

## December 6, 2026 · Twin Grip direct equipment deployed

OVH reopened with 12 zone workers on gameplay commit `778f34be5`. Train Twin Grip and drag a second eligible two-handed weapon into Secondary. Dropping a replacement on either hand swaps it. Picking up Primary moves the other weapon to Primary. `#twingrip` remains optional. Fully exit EverQuest and press **Play** to receive signed game release `2026120601`. All 150 public assets passed verification. The AA, saved inventory format and combat rules are unchanged. In-game QA remains open. [Release verification](releases/berserker-twin-grip/direct/README.md) · [Player checks](combat/berserker-twin-grip/README.md)

## December 5, 2026 · Berserker Twin Grip deployed

OVH reopened with all 12 zone workers on the Twin Grip build from gameplay commit `de5575c38`. The live catalog contains family 30205 and rank 49984 at level 1 for 9 AA points. The server verified saved player state before reopening, and the signed launcher serves game release `2026120502`. Player equip, zoning, refund and encounter balance QA remain open. [Live receipts](releases/berserker-twin-grip/README.md) · [Player checks](combat/berserker-twin-grip/README.md)

## December 5, 2026 · Existing gear rounding deployed

Deployed to LocalDev and production after paired native reward-contract tests, forward/replay/rollback rehearsals, full typed-cache/content checks and independent post-open verification. Both runtimes have 12 verified workers, open admission and zero checked native/quest/database errors. The 420 pre-AA combat cases are historical evidence; a separate 36-case current-AA matrix completed against the AA shipping baseline, with outcomes and limitations retained in its report. Four additional controlled Mana Blaze cases verify native landing and resource scaling; interrupted raid casts are retained separately. Production preserves the current AA world, loader, client and character data. Player acceptance and public wiki publication remain open. [Scope and player checks](items/stat-rounding-20261205/README.md).

## December 5, 2026 · THJ AA completion live on OVH

OVH is open on main gameplay commit `32313f239`, paired with signed launcher release `2026120501`. The world and all twelve zone workers passed the release checks. The ring was the sole item added, and Volatile Mana Blaze accounted for the two spell-cache changes. Existing AA ownership and progression matched through reopening. Ancient Attunement retains its East Commonlands tunnel destination. [Production receipt](releases/thj-aa-completion/ops/production-status.json)

The live catalog covers 2,111 ranks in 573 Nightcap families. Thirteen archive-only rewards remain documented pending evidence of their THJ acquisition routes. Fully exit EverQuest and press **Play** to obtain the paired files. Manual player and balance QA and public wiki publication remain open. [Scope and in-game checks](releases/thj-aa-completion/README.md)

## December 4, 2026 · Item Attunement spends all points

Deployed main346d31975 after the owner requested one-click full-wallet training with no confirmation. A single guarded item/profile update sets unspent AA points to zero and permanently accounts for every point. Invalid training costs nothing; valid final-tier excess is lost. The per-point XP price and existing free General rank stay. All12 workers run zone17ee7fc2 with stable identities and zero native, quest or database errors. Existing ownership/wallet/XP, fresh stopped backup, saved-state/market, rules, runtime files, caches and other services passed preservation checks. Signed game2026120401 changes one description line, retains149assets/URLs and verifies all150HTTPS files. Fully exit EQ and press Play for the updated text. Bulk player QA and public wiki publication remain open. [Evidence and exact QA](releases/item-attunement-all-20261204/README.md)

## December 4, 2026 · Item Attunement RoF2 visibility corrected

Corrected the owner-reported missing entry on Palwar: RoF2 never enumerates old rank50001, and type3 selects Class. Rank49998/type1 now selects General, retaining family, signed strings, free unlock and one-point conversion. Main5c382efc is deployed over the current Classic build; all12 mapped workers run zone79fe4d56 with stable identities and zero native, quest or database errors. Fresh stopped backup, saved-state/market, rules, runtime files, caches, other binaries/services and signed channel are preserved. Native red/green,22 cooldown checks and29 Windows+29 Linux rollout checks pass. Reconnect and reset AA filters; owner visible purchase/training QA remains open. The public wiki is unchanged. [Evidence and exact QA](releases/item-attunement-visible-20261204/README.md)

## December 4, 2026 · Classic balance live for testing

Main PR548 is deployed on LocalDev and production with twelve stable workers each, open admission and zero native, quest or database errors. Rounded stats cover 702 stock families; Light Healing scales better and held-class Kick/Frenzy are corrected. Greater Healing, custom definitions, ownership, client pairing and untouched cache records are preserved. Player acceptance and remaining build gaps are explicit. [Status and receipts](balance/classic-20261204/release-status.json) · [Player checks](balance/classic-20261204/QA.md) · [Measured limitations](balance/classic-20261204/melee/RESULTS.md)

## December 3, 2026 · Item Attunement AA live for testing

Deployed after the completed AC/STR release on main 1e39f8598. All twelve production workers map zone cc1dfc09 and stayed stable across fifteen seconds; native, quest and database errors are zero. A fresh stopped backup, saved-state/market, rules, quests, caches, other binaries and unrelated services passed preservation checks. Signed game 2026120301 is published with all 150 HTTPS files verified, including 149 retained assets. Fully exit EQ and use normal launcher Play. Owner in-game and balance acceptance remain open; the public wiki is unchanged.

## December 4, 2026 · Heroic STR and shield AC live

Main source 19e256a88 is deployed on OVH with 12 stable workers, zero restarts and open admission. LocalDev retains its separately built AC-only variant. No item, spell, AA or client data changes. [Verified production deployment](combat/heroic-shield-ac/production/production-verified.json) · [Player QA](combat/heroic-shield-ac/QA.md)

## December 3, 2026 · Heroic STR and shield AC candidate

Post-cap heroic STR AC and consistent shield/augment protection are on dev/test and installed on LocalDev, with 12 verified workers and unchanged caches/quests. Production and main are unchanged; owner in-game sign-off is open. [Evidence and exact checks](combat/heroic-shield-ac/README.md)


## December 2, 2026 · Raid instance difficulty live on OVH

All 12 workers ran the native-health and native-damage Raid build. The December 4 AC release carried it forward. In-game QA remains open. [Verification and player checks](dungeons/raid-native-difficulty.md)

## November 30, 2026 · Player bag sorting deployed for QA

The player command `#sortbags` groups ordinary carried-bag items by category and name. LocalDev and OVH are running the tested zone with 12 verified workers each. Reconnect and test with an empty cursor. Existing stacks and instance metadata are preserved by the inventory transaction. In-game acceptance is open and the public wiki update is staged. [Deployment and player checks](releases/bag-auto-sort/README.md)

## November 27, 2026 · Universal 7% Ascended ordinary drops live

All eligible ordinary equipment and bags now have a 7% Ascended chance per fresh drop. OVH reopened with 12 healthy zone workers. Production rules and the tested native binary were verified after startup. [Live receipt](releases/ascended-seven-20261127/ops/production-verified.json) [Release and player checks](releases/ascended-seven-20261127/README.md)

## November 27, 2026 · Classic fixes live for in-game QA

The production gateway reopened with all 12 zone workers healthy after [main PR 539](https://github.com/frank-grimes-jr/nightcap/pull/539). Plane of Fear Cazic is level 55 with 24,000 HP. This initial deployment raised ordinary armor and shields to 4%. Fully exit RoF2 and use the Nightcap launcher to receive the Power Source display fix in game release `2026112701`. Look for **Ancient Attunement** in General after logging in. LocalDev verified the missing Recall rank persisted across two Cairnwright logins. The owner kept the class-17 Hailstone preview update privately staged. The public preview can still hide that entry. The full encounter and visible item and hotbar checks are open for players. [Production verification](releases/classic-qa-20261127/ops/production-verified.json) · [In-game QA](releases/classic-qa-20261127/QA.md)

## November 25, 2026 · Classic sympathetic inventory clicks live for player QA

Right-click any of six Ascended Classic items from inventory. Healing I comes from Moonstone Ring, White Gold Necklace and Jagged Band. Strike I comes from Runed Lava Pendant, Ring of Xorbb and Djarn's Amethyst Ring. Main PR 534 reached production with six changed item definitions and 12 healthy workers. Reconnect and test a loose item and a bagged item. The [public Equipment guide](https://wiki.nightcapgame.org/equipment.html#stock-sympathetic) is published. Player acceptance remains open. [Production verification](releases/sympathetic-inventory-20261125/production-verified.json).

## Dwarf Cairnwright in the opt-in Hailstone client (2026-11-22)

LocalDev authenticated a new Dwarf Cairnwright, saved class 17 through camp and relog, and resolved Strike Cairn and Sound the Seam from the spell gems. A separate Warrior added and released Cairnwright through the Ancient Chronicler across fresh logins. The production zone and gateway are running. Windows launcher 0.8.0 offers **Play Hailstone preview** in signed desktop release `2026112202`. The primary game asset channel is `2026112201`. The public launcher, desktop and matching source passed HTTPS verification against the release digests. The player guide and wiki have been published. Live QA confirmed Dwarf class-17 creation, both saved spell gems, cairn placement and the Sound the Seam validation messages on Testern. Clear-seam resolution, relog and the Chronicler remain open on live. [Acceptance and player test steps](qa/cairnwright-hailstone/README.md)

## Native target and item windows in production (2026-11-22)

Signed launcher release `2026112201` delivers NPC level and class, per-slot worn comparison and private item notes. The public envelope and all four client files passed HTTPS verification. The Combat and Equipment guides are in wiki release `20261122-native-qol-v1`. In-game QA is open. [Release and QA](releases/native-client-qol-20261122/README.md)

## Cairnwright creation on LocalDev (2026-11-22)

LocalDev now runs the Cairnwright world and eight matching zone workers. Admissions are open. Startup loaded the creation data, and the processes mapped the verified item and spell caches.

The QA client displays the seventeenth button. After the owner clicked it, the client submitted Warrior at both name approval and creation. Local PEQ now contains the Dwarf/Brell creation combination and class content. The owner test for creating and reloading a primary Cairnwright remains open. [Local client and database evidence](qa/cairnwright-creation-20261121.md#november-22-localdev-character-creation)

## Cairnwright server and guides deployed (2026-11-21)

Main includes PR533. The production world and 12 zone workers run the Cairnwright candidate. The Ancient Chronicler can grant and release the discipline in slots two and three. The official wiki and private player guide describe the level-one spells. Launcher release 2026112101 lacks the paired client update. The native starting-class button and player acceptance remain open. [Deployment and testing](releases/cairnwright-20261121/README.md)

## Classic equipment paths — deployed (2026-11-21)

Main PR523 / 688932e2 is deployed as classic-equipment-paths-20261121-v1 after the ornament rollout. All 636 native pairs pass on reproduced shipping bceda35d. Production rehearsal and activation changed 596 item definitions, preserved 324200 other cache records including all ornaments, and corrected Temple of Solusek Ro access. Fresh stopped backup, saved-state/market preservation, 12 healthy workers, zero errors/restarts and reopened access verified. Existing healing strength, custom augments, ornament runtime and client2026112101 remain unchanged; reconnect. Wiki v4 is prepared over the published ornament wiki but is not published. Manual player QA remains open. [Release evidence](releases/classic-equipment-paths-20261121/README.md) · [QA](releases/classic-equipment-paths-20261121/QA.md).

## November 21, 2026 · Equipment ornaments live

Main PR526 adds cosmetic sockets, a single-donor exchange beside the East Commonlands Epic Forgemaster and a shared worldwide ornament roll. The production rehearsal added 14,768 statless designs and preserved all 310,028 previous cache records. The server and public wiki are live. All twelve zone workers passed runtime checks. Owner RoF2 visual QA remains open. [Catalog, pairing and in-game QA](items/visible-ornaments/README.md).

## November 21, 2026 · Item-name colors published

Main PR 517 (`c65d6adc`), signed client `2026112101` / proxy `0.13.7-dev` and wiki `20261121-item-name-colors-v1` are published and verified. Usable inspection names, Advanced loot and Bazaar seller text use Regular green, Polished blue, Exalted purple and Ascended orange. Equipment warnings remain. All 148 signed descriptors/history verify; 146 unrelated assets and five service identities stay unchanged. All 631 wiki files and private 404s verify; 627 outputs preserved. Fully exit EQ and use launcher Play. Native chat/merchant/buyer lists and tooltips remain outside this release; in-game visual acceptance is OPEN. [Evidence and QA](releases/item-name-colors-20261121/README.md).

## November 21, 2026 · AA purchase responsiveness deployed

Main PR515/faaae0f9 is deployed on all12zone workers with access open. Each purchase avoids the100-slot reset sweep; active deadlines, ownership and costs remain unchanged. Exact shipping reproduction/full native build,21cooldown tests,49native-client checks,5adjacent tests and10Windows/Linux rollout fault tests pass. Fresh stopped backup, saved-state/market, runtime-file, cache/client/service checks pass. Official wiki20261121-aa-purchase-latency-v1 verifies all631files. Owner visible-freeze acceptance remains OPEN. No client download; reconnect after maintenance. [Evidence and exact QA](releases/aa-purchase-latency-20261121/README.md).

## November 21, 2026 · Broad Classic focus and defense deployed

119 stock families / 476 definitions now provide 84 casting-focus and 40 defensive worn additions, with five overlaps. Dev/test/main, zero-player production activation, all twelve workers verified. Official wiki release 20261121-classic-defense-v1 is published and all 631 public files are verified. Native 188 pressure pairs / 259 defensive pairs and full SQL/cache rehearsal pass. Healing strength and custom content are preserved; player encounter acceptance remains OPEN. [Evidence](items/classic-defense-coverage/README.md) · [Exact QA](releases/classic-defense-coverage-20261121/QA.md).

## November 20, 2026 · Classic stock focus coverage deployed

19 stock families / 76 definitions now provide broader haste, healing and mana-preservation coverage. The mana-only correction removes unintended savings without reducing healing strength. Dev/test/main, zero-player production deployment and all twelve workers verified; the official wiki is published. Native 144 paired category and 260 paired pressure comparisons pass. Visible player acceptance remains OPEN. [Audit, evidence and QA](items/classic-focus-coverage/README.md).

# Current Nightcap status

## November 20, 2026 · AA availability deployed

Mastery of the Past access fix passes native purchase/packet tests and a full shipping build. Existing 489 families / 1,845 ranks remain unchanged. Dev/test/main promotion and zero-player production deployment passed; all12workers and the public wiki verified. Visible player acceptance is open. [Audit and QA](audits/aa-availability-20261120/README.md).

## November 20, 2026 · Fast direct healing

Minor Healing and Light Healing now receive a flat Heal Amount floor on original casts. Greater Healing, Healing, custom spells and Paladin healing procs are unchanged. Sympathetic caps and worn-heal precedence are preserved. Test/main promotion and production deployment passed; all12workers and the public wiki verified. Controlled native pressure/proc tests pass; real-player encounter acceptance remains open. [Evidence and player QA](combat/fast-healing/README.md).

## November 20, 2026 · Guise ALL/ALL correction

All four Guise qualities are ALL/ALL on production. The rebuilt cache verified four class-only changes and 310024 identical records; all twelve zone workers and the open gateway passed verification. Dark Elf right-click settings are retained. Native player acceptance and Guise guide publication remain open. [Receipt](items/guise-all-classes/production-verified.json). [Migration and player checks](items/guise-all-classes/README.md).

## November 20, 2026 · Inventory scrollbars removed

Main PR492 and signed client2026112001 remove both main Inventory scrollbars. The existing layout, equipment and separate Stats scrolling remain. Signature and served XML/DLL/catalog verify; all 147 other assets and five running services are preserved. The matching wiki is published with rollback rehearsed. Fully exit EQ and use launcher Play. Native visual QA remains pending. [Evidence and exact QA](releases/inventory-no-scrollbars-20261120/README.md).

## November 14, 2026 · Classic augment stacking validation

Measured full Classic loadouts on the shipping runtime. Corrected RoF2 insert and swap socket validation. The gameplay release is live on all 12 production workers. [Measurements and client QA](items/classic-augment-stacking/README.md).

## November 14, 2026 · Automatic title follow-up

Automatic milestone/login awards, native title alerts plus chat, and equivalent suffix choices are active on all twelve open production workers, main PR486/33a7f38a. The current rest world/rules, caches, client and stable awards are preserved. The public Titles guide is published and verified; native player UI acceptance remains open. [Release and exact native QA](titles/automatic-suffix-20261114/README.md).

## November 14, 2026 · Post-combat recovery live

Remove normal and raid recovery delays and raise the eligible HP and mana fast-regen floors by 10%, rounded to whole points. Both test encounters passed and all 12 production workers verified the matching release. [Deployment receipt](combat/post-combat-regen/production-verified.json). [Installation and QA](combat/post-combat-regen/README.md).

## November 14, 2026 · Classic raid worn and focus effects

Six stock reward families gain class-appropriate focus or worn effects across four qualities. [Effects, audit and player QA](items/classic-raid-focus/README.md). Production verified all 24 changes and 12 workers. [Release](releases/classic-raid-focus-20261114/README.md).

## November 14, 2026 · Earned titles activation

Active and verified on all twelve open production workers, main PR475/b824e0d2. Catalog1 is enabled and `#titles` is public. Signed client2026111301 and the completed prismatic baseline are preserved. Palwar’s logged Nagafen victory received named-only credit. The later automatic follow-up above checks this credit on login without #titles. The current public guide is published and verified. Native visible picker/nameplate/notification acceptance remains OPEN. [Evidence, incident resolution and exact player QA](titles/deployment-20261114/README.md).

## November 14, 2026 · Tunnel augment distiller

Della’s Jewelcrafting Supplies in East Commonlands stocks the Perfected Augmentation Distiller in slot 105. The RoF2 Remove action returns the augment to the cursor and keeps the equipment. Production slot 105 verified November 14. All 104 prior rows, 12 workers and five services were preserved. East Commonlands was unloaded and loads the new stock on entry. Native player QA remains open. [Deployment receipt](items/tunnel-distiller/production.json). [Stock migration and in-game checks](items/tunnel-distiller/README.md).

## November 14, 2026 · Guise of the Deceiver

OVH installed the Lower Guk assassin’s 20% bonus drop at 3:55 p.m. Eastern. The production-container Lua checks passed and Lower Guk was unloaded. Fresh assassins roll the bonus after the next zone boot. [Deployment receipt](releases/ghoul-assassin-guise-20261114/verified.json) · [Player QA](items/ghoul-assassin-guise.md).

## November 14, 2026 · Classic Prismatic augments

Three craftable Prismatic scales and rounded stats on nine Classic stock augment families. [Recipes, stats and player QA](items/classic-prismatic/README.md). Production verified all 12 workers and the rebuilt item cache. [Release](releases/classic-prismatic-20261114/README.md).

## November 14, 2026 · Rage and Bloodlust duration

Rank-one Rage of Rallos Zek and Bloodlust use 12- and 24-second timers measured from application. Check the buff at early, middle and late tick offsets, with duration focus and after zoning. [Player QA](combat/thj-aa-duration/QA.md). Production verified all twelve workers after reopening. [Release evidence](releases/fixed-aa-duration-20261114/README.md).

## November 14, 2026 · Heroic INT and WIS on spell effects

Spell gem casts and activated AA spells retain the heroic multiplier on eligible direct damage and healing. A proc or combat skill previously received that multiplier independently, even when the same spell was already being cast. The correction keeps the separate item bonuses. All twelve OVH zone workers passed after deployment. [Production verification](releases/heroic-cast-sources-20261114/ops/production-verified.json). [Measurements and player checks](combat/thj-heroic-casts/QA.md).

## November 13, 2026 · Bow scaling and Backstab selection live on production

Normal player bow hits scale with heroic DEX alongside the existing flat bonus and earned AAs. Eligible held Rangers now get the stationary-target bow benefit at the normal level threshold. Backstab chooses the stronger eligible one-hand piercer, accounts for target immunities, and honors Rogue held in any class slot. Twelve production zone workers verified, with open admissions and unchanged signed client 2026111301, item and spell caches. In-game player QA remains open. The official wiki now documents both changes. All 631 files matched the approved release over HTTPS. [Public verification](releases/thj-combat-20261113/wiki/public-verification.json). [Release, validation and recovery](releases/thj-combat-20261113/README.md).

## November 13, 2026 · Backstab weapon selection

Player Backstab compares eligible equipped one-hand piercers. A stronger secondary can win, including when the primary cannot backstab. Ties favor the primary. [Validation and player checks](combat/thj-backstab/QA.md).

## November 13, 2026 · Normal bow damage and heroic DEX

Ordinary player bow attacks gain a heroic DEX percentage alongside the existing flat ranged bonus. The calibration follows the documented 100, 200, 250 and 300 heroic DEX examples and continues the last slope beyond 300. Paired normal-arrow tests with and without Archery Mastery and Bow Mastery found the missing multiplier. A separate level-51 check confirmed the stationary-target bonus now recognizes held Ranger. [Bow QA and expected behavior](combat/thj-bows/QA.md).

## November 13, 2026 · Classic sympathetic clicks live on production

Ascended Runed Lava Pendant (Solusek’s Eye) grants Strike I and Ascended Moonstone Ring (Lower Guk) grants Healing I. A fully qualifying original spell can add 5% of its largest resolved direct HP component, rounded down and capped at 48. The ring retains Extended Range II. OVH reopened with 12 verified zone workers and signed client 2026111301. Players should exit EverQuest and select Play in the Nightcap launcher. In-game acceptance and full-encounter balance remain open. [Release verification](releases/sympathetic-clicks-20261113/README.md).

## November 13, 2026 · Classic sympathetic clicks installed on local test

Two earned Ascended jewelry clicks grant rank I self buffs. Runed Lava Pendant supplies Strike and Moonstone Ring supplies Healing. Other stock tiers, drop tables and the Ring’s Extended Range II remain intact. The expansion catalog carries previously released ranks forward and requires an explicit entry for a higher rank. All eight test zone workers loaded the paired zone and caches. First-minute progression healing rose 4% on both dragons; the full-fight 3–5% target and owner RoF2 QA remain open. [Item sources, era review and in-game QA](items/sympathetic-clicks/README.md).

## November 13, 2026 · Stock worn ATK live on production

OVH now serves the updated Polished, Exalted and Ascended tiers for 135 stock gear families. The 405 changes affected only worn ATK. The other 309,611 cached items were byte-identical. All 12 zone workers passed startup checks and admissions reopened. The 250 base worn cap and signed client 2026111202 remain current. Player item-window and encounter checks are open. [Production verification](releases/stock-worn-atk-20261113/README.md) · [Equipment guide](https://wiki.nightcapgame.org/equipment.html#stock-worn-atk).

## November 13, 2026 · Stock worn ATK installed on local test

Local test now serves all 405 approved tier values across 135 stock families. Its legacy ATK generator left 371 rows to update and 34 already correct. All eight zones mapped the verified cache. Tests covered RoF2 item packets, native equip/remove/re-equip, recommended levels, the 250 cap and melee mitigation. Six held families keep their earlier values. The subsequent OVH deployment is recorded above. See the [item list and in-game checks](items/stock-worn-atk/README.md).

## November 12, 2026 · Classic raid augments live for player QA

Test PR 433 and main PR 435 are merged. OVH admissions reopened after installing all 16 trophies. Twelve zone workers run the Inventory-compatible raid build, signed client 2026111202 remains current, and the stopped backup was independently verified. The public raid guide and all 16 item pages are published. Real chest/LORE, capstone swaps, home-zone encounters and Yael’s public acquisition remain open. [Live verification](releases/classic-raid-augments-20261112/deployed.json) · [Player QA](releases/classic-raid-augments-20261112/QA.md).

## November 12, 2026 · Classic raid augment candidate

Sixteen individually LORE chest augments use independent boss rolls and a shared 90-second capstone cooldown. Source candidate for Classic raid progression. Across 1,278 local encounter runs, the 138 comparable three-kill screens in the original matrix gave no median speed improvement above 5%. Public Yael acquisition and RoF2 player acceptance remain open. [Evidence and exact QA](items/classic-raid-augments/README.md).

## November12 — Inventory combat summary published for live testing

PR434/ab2e8d87, zoneb737e641 and signed2026111202/proxy0.13.6 are deployed;
admissions open. Main Inventory shows AC/MIT/AVD/ATK/DMG/HEAL and green current,
white actual caps, gold heroics. MIT/AVD are server combat ratings; heroics are
already included in current values/caps. No balance or player-state repair.

All12workers, stopped backup/save-state/market/preservation checks and required
native/fault suites pass.148canonical HTTPS client assets/signature/pair and
614public wiki hashes/security/private denials verify;145other client descriptors
and609wiki outputs preserved. Fully exit EQ/use normal launcher Play. Native
visual, gear/buff/shield and lifecycle owner QA remains OPEN.
[Observed release and exact QA](releases/heroic-stats-inventory-20261112/README.md).

## 2026-11-12 — Player DoT initial damage removed (deployed for live QA)

Player instant DoTs now skip only their negative one-time landing damage,
including direct-damage scaling and resource taps. Instant casting, normal ticks,
positive one-time heals, debuffs, ordinary nukes and non-player behavior remain.
Main gameplay PR426/a97c55d0 and source8a351145 deploy zone7b61b5ac on all12workers,
preserving the intervening Imitate Death fix, Quick Buff, native pair, quests,
caches and client2026111201. No client download or SQL/rule/schema change.
The fresh production audit distinguishes986initial-hit definitions from2643
without; this is not the legal player pool. Eleven focused spell/timing tests,
15Linux release-fault tests, shipping reproduction and full-TU compile/link pass.
Stopped backup, exact saved-state/market checks and independent healthy/native
verification pass; player access is open and no player snapshot was restored.
Wiki20261112-dot-ticks-v2 verifies613HTTPS files/headers and five private denials,
retaining609outputs and all services/config/downloads. Historical global wiki
source drift and the pre-existing Build Lab pin failure remain flagged. Owner
in-game/balance acceptance is OPEN. Exact proof and arena/spell QA:
docs/balance/dot-initial-damage-20261112/.

## Earned titles - November 12 candidate

77 cosmetic titles and wiki requirements are implemented on feature/earned-titles. Storage installs disabled; no production changes or public publication. Native compilation, policy and storage results are recorded separately in docs/titles/. Main PR428 is merged. The owner-authorized Titles wiki preview is published in 20261112-earned-titles-v1: all614HTTPS hashes/headers verify, with rollback/private-download/service preservation. Source/evidence: docs/titles/wiki-release/. Native server activation and normal-player QA remain pending; titles are Not released.

## 2026-11-12 — Imitate Death zero cooldown deployed for live QA

Owner explicitly requested live implementation. Main PR425/1d763739 and zone
7bb5bd17 are deployed; all 12 workers and the unchanged world/shared-memory pair
verify, with player admissions reopened. Family420 has no authoritative reuse,
including old saved waits. Earned Monk access, native casting and existing effects
remain; basic Feign Death and unrelated timers stay unchanged. RoF2's nominal
one-second display enables Make Hotkey while reset packets keep actual reuse zero.
No client download is needed; relog to refresh AA state. Current shipping binary
reproduced before the one-TU change, with 2857 source files/840 dependencies and
146 retained link inputs verified. Stopped full backup, normal saved-state/market
and service/content/cache/client preservation pass; no player snapshot restored.
Wiki20261112-imitate-death-v1 publishes Combat/Change Log/search with 610 of 613
files retained. Public HTTPS verification is recorded separately. Native in-game
hotkey/aggro and combined-build balance acceptance remain OPEN. Exact proof,
transport recovery and player QA: `docs/releases/imitate-death-20261112/`.

## 2026-11-12 — Quick Buff Make Hotkey correction (deployed for live QA)

Owner testing found the AA-window Make Hotkey control disabled on earned rank3. Follow-up PR423/60d51362 is deployed with zone3eeb72c9; admissions restored after guarded backup/restart and native/saved-state checks. RoF2 requires positive presentation reuse; family48 now advertises1 while authoritative reuse stays0 and every own timer packet explicitly resets readiness. No client asset/counter, ownership, mana, content, rule or cache change. Exact native gate/receiver36checks, identity17tests and rollout9fault tests pass. Generic detail may show nominal1second. Wiki20261112-quick-buff-v2 verifies613public files/headers with610retained and five private denials; all five services stay unchanged during publication. Visible creation, repeated activation and balance QA remain OPEN. Evidence: docs/releases/quick-buff-20261112/hotkey-fix/.


## November12 — Initial Quick Buff paired release (superseded by hotkey correction above)

Main PR422/a2ae50f0 and the guarded paired release are live; admissions open.
Quick Buff instantly casts eligible memorized buffs for50%maximum mana once,
with no reuse and normal self/group/pet delivery. Existing earned ranks remain;
passive buff haste is replaced. The initial zone1fe268a1 release preserved the
current augment-icon world/shared pair and newer Hate source. Full build, native
regressions,28Linux publication/operator fault checks, stopped backup and normal
boot/market/data preservation pass. Signed2026111201 verifies all148HTTPS assets;
wiki20261112-quick-buff-v1 publishes six changed outputs with607retained. No
player snapshot restore. Fully exit EverQuest, press launcher Play, select Quick
Buff in the AA window and choose Make Hotkey. Visible hotkey/delivery, group/pet
and combined-balance acceptance remain OPEN.
[Release, recovery and exact QA](releases/quick-buff-20261112/README.md).

## November 12 — Augment icons repaired and fix deployed

Main PR420/1568fb71 and the matched native world/zone/shared_memory pair are
deployed; access is open. Stat augments preserve host icons and existing cosmetic
transformations. Five confirmed Palwar icon overrides were repaired with all
augments and every other field preserved across205inventory rows; unrelated
inventory is unchanged. Fresh stopped backup, native/boot/market checks and
independent running identity verification pass. No client update is required.
Wiki20261112-augment-icons-v1 verifies all613public hashes;607files retained.
Owner visual/gameplay acceptance stays open. [Evidence and exact QA](items/augment-icons-20261112/README.md).

## November7 — The Last Lantern deployed for live QA

Main8d75f8da contains the campaign; the paired OVH runtime is healthy with
admissions open. Twelve chapters per playthrough use16Tasks/64activities, eight
private memories, recurring companions, eight useful coordinated armor pieces,
four fits, earned40/46/50 refits, the oath charm and memorial/title.
Native Tasks authorize progress; stable receipts and atomic refits preserve
complete item instances. All309,871old cached items and unrelated spell records
are preserved;128armor afterimages and the129new items verify. Thirteen compiled
controls, real MariaDB/24DBI checks,53quest assertions and32native combat runs pass.
Signed2026110701 is published: all148HTTPS assets, signature, preserved38older
notes and current proxy/catalog pair verify. Wiki20261107-last-lantern-v2 has613
files, retaining unrelated current content; the private guide's journal-only
correction preserves its four assets/access rules. Fully exit the game, press
launcher Play, and hail the Ancient Chronicler in East Commonlands at level20.
Normal-player paths, scene/pathing/brand, group/pet/SSF, armor rendering and full
combined-balance acceptance remain OPEN. No stale player snapshot was restored.
[Deployment, forward recovery and exact QA](adventure-journal/release-20261107/README.md).

## November7 — Advanced loot repair published for live QA

Owner-approved main PR418/af4170d8 and signed2026110605/proxy0.13.5 are published.
Filters/skin reload auto-open, off-page growth, typed Search,32px icons and main
Inspect are repaired. Signature/all148HTTPS assets and actual runtime pair pass;
145other descriptors/URLs/history remain. All five services are unchanged, with
no server restart, SQL/cache/player or installed-client write. Fully exit EQ and
use launcher Play. Wiki510public files/security/private denials and rollback
verify,507files preserved. Native visual/gameplay acceptance remains pending.
[Release, recovery and exact QA](releases/advanced-loot-bugs-20261106/README.md).

## November6 — Instance Keeper Raid/Grind repair deployed for live QA

Owner-approved main PR415/44a8247d is deployed on OVH; player access is open.
Zoneb3ec16082368e0d1 preserves the current automatic Stats/#augstats command archive,
signed client and world/shared_memory pair. All12zone hashes,51schema/671content
checks, all441actual live item-cache guards, unchanged content/rules/cache/commands
and104saved-state table boot model verify.
Fresh stopped backup integrity and one expected market rotation passed. No SQL,
cache regeneration, client update or player/run snapshot restore. Owner entry,
complete-run and balance acceptance remain open. Public wiki repair note/guide
verifies all510HTTPS files,507preserved, with rollback/private-route safeguards.
[Release, recovery and exact QA](dungeons/readiness-20261106/README.md).

## November6 — single Shield Block display published

Owner requests one plain Shield Block total. Published2026110604 removes the
redundant augment row, retains normal font and includes augment bonuses in the
same total. Signature/148descriptors/served XML+pair and147retained hashes verify; wiki510files
and unchanged services pass. Native/DLL/runtime unchanged; no restart. [QA and evidence](releases/character-stats-shield-block-20261106/README.md).

## November6 — Stats function reported; font correction published

Owner confirms Stats functions. Smaller added rows are corrected to the native
font/row height; Hunt aug block names the portion already included in total block.
Signed2026110603 is published/verified: Inventory XML only;147assets and proxy0.13.4
retained. All148HTTPS hashes/signature/pair verify, wiki510files/private guards pass.
Native runtime/services were not restarted.
Revised font/scroll/resize QA remains open. [Details](releases/character-stats-font-20261106/README.md).

## November6 — automatic equipped Stats deployed; owner QA open

Main PR410/313d497c is deployed on OVH with access reopened. Inventory Stats has
server-backed totals/caps, Shield Block, strongest Hunt contribution, relative
Dodge, item focus potential and worn Faerune. Refresh is silent and automatic.
#augstats remains a diagnostic fallback. No gameplay power, loot, player-data,
cache, rule or command-setting change. Native zone ea6ad532 retains compatible
world/shared_memory. Stopped backup, saved-state/content/native checks passed.

Signed2026110602/proxy0.13.4 is published:148hosted assets/signature/pair verified;
only DLL/catalog/Inventory XML changed,145other descriptors/URLs preserved.
Fully EXIT EQ/use launcher Play; relog alone cannot replace the loaded DLL.
Wiki20261106-character-stats-v1 passed510-file/rollback/private-download/service
checks. [Details and exact Palwar/The Hole QA](releases/character-stats-window-20261106/README.md).
Native pixels, scrolling, actual live refresh and owner gameplay acceptance remain
open. Automated native fixtures and delivery checks are separate from acceptance.

## November6 follow-up — augment descriptions/totals live; owner QA open

Main PR408/3343d6c8 is deployed on OVH; access is open. The self-only #augstats
report shows actual equipped Shield Block, Shielding and other combat totals,
current caps/headroom and stacking. No item power, drops or cache changes.
Signed client2026110601/proxy0.13.3 is published: all148HTTPS assets/signature/pair
verified;146unrelated assets preserved. Fully EXIT EQ/use launcher Play for
normal item Description text showing +1% Polished/Exalted and +2% Ascension Hunt
shield block, worn-socket/shield requirements and strongest-only stacking.

Wiki20261106-augment-description-v1 passed510-file publication, private-download/
service preservation and rollback checks. [Details and exact native QA](releases/augment-item-window-20261106/README.md).
Native visible/gameplay acceptance remains open; isolated native text checks
and delivery verification are separate from owner acceptance.

## November 6 — Augments deployed; live QA open

Owner-approved augment-only main PR #406 is deployed on OVH; player access is open.
All 232 item updates, zone 48/186 enables, matching native image and shared cache
passed verification. All 309,639 unrelated cache definitions were preserved.
Fifty Classic pools and both expeditions now use 1.5% augment rolls for any
unowned killable NPC, including guards and scripted adds; six dormant pools stay
disabled. Gear eligibility remains separate. Accepted exotic icons use stock
client assets: no download required, fully relog before testing.

Wiki release `20261106-augment-audit-v2` passed full 510-file public verification
and rollback rehearsal. [Full augment list](https://wiki.nightcapgame.org/augment-audit.html),
[release receipts and live QA steps](releases/augment-audit-20261106/README.md).
Artwork accepted; gameplay/balance acceptance remains open. Separate capacity
configuration was excluded. Existing world/shared_memory and signed client retained.

## Power Source training display — November 4, deployed

Items training in the Power Source slot now show `[Training N%]` (or `[Trained]`) in
their name, updated each percent, and the client no longer adds their stats (or
their augments'). Zone only, live on OVH since 09:55 UTC: stopped backup, saved
state, rule catalog and contract verified; access reopened; no client update. Owner
in-game test is open. [Release, receipts and test](releases/power-source-xp-display-20261103/README.md).

## NPC Death Touch removed — November 3, deployed

No NPC casts Death Touch anymore: all 17 production spell-list entries (Keeper of
Souls, The Spiroc Lord and 23 other NPC types) and eight scripted casts are removed.
Verified stopped backup, player state preserved, gateway reopened. In-game QA and
the wiki Features/Recent changes update are pending.
[Evidence, rollback and QA](releases/no-death-touch-20261103/README.md).

## 2026-11-01 — Per-zone Hunt drop rates deployed

Zone Hunt augments now drop at 1.5% per eligible kill (was 0.5%); equipment stays
0.5%. Rates live in `nightcap_zone_hunt_zones` and come only from
`config/zone-hunt-rates.json`. Main PR #396; live on OVH since 2026-11-02 00:31 UTC
(zone `90717ac7`, all 12 zones, access open, no client update). Wiki
`20261101-hunt-rates-v1` is published. OVH has 678 MB free, below the next
release's preflight reserve. In-game QA is open:
[release notes](releases/zone-hunt-rates-20261101/README.md).

## 2026-11-01 — Solo self-found mode deployed for live testing

Opt-in, permanent SSF characters (tunnel Ancient Chronicler, `walk alone`, level 1). They
cannot trade, use either bazaar, parcels, the shared or guild bank, or group or raid with
players. They earn no passive AA. Main PR #391; live on OVH since 21:27 UTC (zone
`2ca5fa0e`, all 12 zones, access open, no client update). The oath first went
to an unspawned PoK script; it moved to the tunnel Chronicler at 22:04 UTC (quest
reload, no restart). Wiki `20261101-ssf-v1` is published. In-game QA is open:
[release notes and QA](releases/ssf-mode-20261101/README.md).

## 2026-11-01 — Lootless respawns after zone boot, deployed

Zone-state boot applied dead-spawn placeholders to fresh respawns, wiping their
loot and quarantining them as `invalid` permanently. Palwar's Nagafen's Lair run
hit 23 such fire giants plus Lord Nagafen; 43 NPCs are flagged server-wide.
Zone-only fix is on main (PR #389) and live on OVH since 15:36 UTC: all 12
zones verified, access open, no client update. In-game loot QA is open: [diagnosis, fix and QA](ops/npc-placeholder-loot-20261101/README.md).

## 2026-11-03 — Power Source item experience deployed (enabled) for owner testing

`Items:PowerSourceItemXP` is **on** in production since 19:42 UTC. Paired world/zone/
shared_memory were rebuilt from the deployed Hunt-rates source (SSF-era files merged
without conflict); stopped backup, exact rule catalog, saved state and contract checks
passed; access reopened; no client update. In-game behaviour, custody and the 4–8 hour
pacing are unverified; owner is testing. Wiki not published. Disable: `#rules setdb
Items:PowerSourceItemXP false` + `#rules reload` in each zone; keep these binaries.
[Release, receipts and test spike](releases/power-source-xp-20261103/README.md).

## 2026-10-30 — Power Source item experience candidate (superseded: deployed 2026-11-03)

Source is on dev/test through PR383/384. The promoted test tree exactly matched
the tested integration. Main and runtime activation remain gated on owner QA;
no public wiki publication is claimed. Receipt: `items/power-source-xp/promotion.json`.

An additional combat-XP path advances supported equipment/Hunt families through
their existing four qualities. The Reforging Box remains. Candidate costs are
80/160/240 comparable-kill equivalents: the owner's 4–8-hour full-path target
at a modeled 60–120 equivalents/hour, pending timed gameplay measurements.
The rule defaults off. Native policy, actual award failure injection, metadata,
slot admission, AA/grip/Bazaar regressions and disposable MariaDB checks pass.
Thirteen changed translation units and the full paired world/zone/shared_memory
build pass. Independent source review found no blocking issue for the disabled
candidate. Real-client/custody/effect checks and measured pacing remain pending.
Wiki previews are local and
marked Not released. No runtime deployment or owner acceptance is recorded.
Build boundary, disable/recovery and exact in-game checks:
[Power Source XP QA](items/power-source-xp/QA.md).

## 2026-10-30 — Faction standings deployed for live testing

Player `#factions` is deployed on OVH: white-text popup, numerical standings,
full-range bars, name search, six-row paging and target-NPC lookup. Existing GM
`#faction` access and all prior command settings are preserved. No client update.
The scoped release changes only zone and excludes augment/capacity candidates.

The guarded whole-game restart retained a fresh verified backup,102saved-state
tables, existing content/quests/caches/client and one normal market rotation.
All12workers,51schema/650content predicates, command access0 and native health
verify before admissions reopen. Independent final verification passes.
Five unused staging originals were losslessly archived under explicit approval;
images/backups/player data and restoration receipts are retained. A pre-shutdown
guard held on three Hate B NULL-to-empty fields; an exact temporary-clone proof
and reviewed continuation preserved that normalization without live content SQL.
Original receipts remain immutable. Native readability/gameplay QA is open;
wiki source is updated, while public faction-guide publication remains pending.
Evidence and recovery: `docs/releases/faction-standing-20261029/release/README.md`.

## 2026-10-30 — Cast-bar issue owner-confirmed resolved

Owner-approved main PR376 and signed client2026103002 correct stale 50-ms client
times for638reviewed non-DoT definitions, including level-1 Wizard nukes. Native
bars now use the matching server base duration. All147other client descriptors,
the newer recall labels, proxy/catalog, history and tombstones are retained.
All148HTTPS assets/signature/runtime pairing verify. No server restart or SQL.

Wiki20261030-cast-bar-v1 updates Launcher, Change Log and search;496other files
retain exact bytes, including Cazic/recall guidance. All499HTTPS hashes/headers
and five private-route denials pass; five service lifetimes remain unchanged.
The original native gauge passes5105checks with the corrected file. Launcher
suites,20Linux client publisher tests,19wiki checks and16Linux wiki recovery tests
pass. The owner replied “fIXED”, confirming the reported Diiv casting-bar issue
is resolved. Wiki20261030-cast-bar-accepted-v1 records that acceptance; all499
public files verify. Broader focus/interruption cases remain separate. Evidence and exact QA:
`docs/releases/cast-bar-20261030/README.md`, `deployment.json` and `QA.md`.

## 2026-10-30 — Zoning capacity fix tested; storage blocks activation

Candidate increases the pool12→20 and shortens only five reviewed version-0
travel-zone timers;613other rows and all dungeon/quest/special timers remain.
Eight capacity/policy checks, eight MariaDB rehearsal groups and independent
installed-quest review pass. No production change or owner acceptance is claimed.

Resource capture: game peak1.54GiB of4500MiB, no OOM events; memory supports the
conservative20-worker budget. Host disk has only512MiB free, below the3GiB
pre-backup/2GiB post-backup release gates. Storage remediation, main sign-off and
maintenance restart are pending. See `ops/zone-capacity-20261030/README.md` for
the exact plan, rollback, five timer values and player QA. Candidate-only wiki
guidance is edited locally, not published.

## 2026-10-29 — Keyless doors deployed

Owner-approved main PR370 and guarded OVH activation clear key and lock-picking
requirements on all194 existing locked doors across48zones, including negative
lockpick sentinels. Only `doors.keyitem`/`lockpick` changed: all19272 rows match
the expected afterimage, with19078 unrelated doors preserved. Guild, trigger,
adventure, quest and zone eligibility remain; player/keyring/item data is untouched.

A verified full PEQ backup preceded the transaction. Two pre-SQL guards stopped
safely: the native hold acknowledgment needed explicit List readback (PR371), then
Paineel naturally unloaded during auth drain (PR372). Exact receipt-gated
continuations applied SQL once. No affected zones remained loaded; future normal
loads read updated definitions. The owned Paineel hold is released, all12 workers
and five service lifetimes remain unchanged, and health passes. No restart,
market rotation, client/binary/cache update or player snapshot restore.

Fourteen operator/recovery tests, seven policy/Hole tests and nine production SQL
rehearsal groups pass. Wiki20261029-keyless-doors-v1 is published: six changed,
493 preserved public files. Owner gameplay QA remains open, including Befallen,
Paineel lift, internal Hole doors and Sky transport. Scope, backup, recovery and
exact QA: `docs/ops/keyless-doors-20261029/README.md`.


## October 29 — regular combat zone augments candidate

Augments now use ordinary native combat-spawn eligibility across public, Grind
and Raid zones, without the old NPC minimum-level/name/source/night restrictions.
The independent augment chance remains0.5% and qualities60/30/8/2; wearable hunt
eligibility is unchanged. Guarded SQL enables Hate B's existing Blackspire Prism
family without adding equipment sources. Pets, services, protected/invisible
actors, temporary adds and restored corpses remain excluded. Native and disposable
MariaDB checks pass, and the full changed native translation unit compiles and
links against authenticated retained Hate build inputs. Main promotion, current
production pairing/activation, publication and owner QA are pending. Integrated the dev/test Hate layout while keeping186 Blackspire augments
and its separately inherited76 equipment mapping. See
`docs/releases/zone-augments-20261029/README.md` and its exact `QA.md`.


## 2026-10-28 — Bazaar price input and readability published

Fixed silent rejection of native UTF16 price fields, preserving bounded ASCII
price validation and server confirmation. Unreadable input now gives feedback
and invalidates stale quotes. Enlarged seller text and controls with explicit
light colors; preserve both previous startup fixes and all native Search controls.
Proxy0.13.2 pairs with its new catalog. Native regressions, full runtime suites,
117guards and19UI/asset tests pass. Main PR357 and signed2026102803 are
published. Owner confirmed the reported issue works, the posting preview appears,
and the larger light text is readable. Broader market transaction QA remains open.
Evidence: `docs/bazaar/seller-panel/posting-readability-20261028/README.md`.

## October 28 — Bazaar startup crash hotfix published

The owner reported client crashes after signed release2026102801. The preserved
dump localizes the null read to native TabBox page insertion: the new Bazaar XML
omits its TabBorderTemplate and PageBorderTemplate. The generator now supplies
the two stock FrameTemplate references. Seven Bazaar regressions (including two
RED/GREEN additions), six gameplay asset tests and five UI tests pass. The candidate
changes only these two XML elements and retains the deployed SoulFire DLL/catalog.
Owner-authorized signed client2026102802 is published with one changed XML and
140 retained descriptors. All141HTTPS assets/signature/pairing verify. Wiki
20261028-bazaar-startup-hotfix-v1 and all499publicfiles verify (three changed,
496retained). A fresh login and native Bazaar acceptance remain pending.
No server restart or player-data change is needed. Evidence and exact QA:
docs/bazaar/seller-panel/startup-crash-20261028/README.md.

## October 28 — paired Paladin and Bazaar repair deployed

Main PR352 (979ec08b0ed1d1e855040fdbab8a95d4a80d01fd) and the authorized OVH
release are complete. Admissions are open. All 12 zone workers, 51 schema checks,
565 content checks and 102 saved-state tables verified; native, quest and database
errors were zero. Seven quest replacements preserve their original backups.
Signed client **2026102801** is published: four changed assets, 137 retained;
all 141 public assets, signature and DLL/catalog pairing verified. Wiki release
20261028-paladin-bazaar-repair-v1 changes seven guides plus search, preserving
491 files; all 499 public files and security headers verified.

The release includes the same-ID SoulFire grip cache repair, assessed weapon
stats, direct Ascended SoulFire/Avenger/Defender rewards and free legacy Defender
exchange. Monk AAs are unchanged. Fully exit EQ and use launcher Play to install
2026102801. Visible swing, immediate shield equip, quests/exchange and persistence
still require owner gameplay confirmation. No SQL or cache migration was needed.
Evidence and recovery: docs/items/paladin-weapon-grip/balance/release/README.md.

## 2026-10-27 — AA-removal experiment complete; reward policy unchanged

[Wu / Way of Steel comparison](items/paladin-weapon-grip/balance/aa-ablation/README.md):
720 new primary fights plus120 timestep controls retain the same captured build,
weapons and native executable. Actual-skill opening DPS drops about52% without Wu,
78% without Steel and88% without both. Corresponding wins are120/120,86/120 and48/120;
the baseline wins120/120. Matched-skill results confirm the large conditional
effects. These are not independent additive damage shares or global nerf targets.
Local synthetic state is restored; no live AAs, items, inventory or quests changed.

The [epic pacing assessment](items/paladin-weapon-grip/balance/aa-ablation/pacing-assessment.md)
recommends direct Ascended delivery for the intended progression pace. It does not
remove the separate forge or implement a reward change. Existing Ascended Defender
47/40 versus Ascended Avenger66/44 is a concrete progression gap; later top-quality
definitions leave replacement opportunities, but actual replacement time is unknown.

## 2026-10-27 — Isolated Palwar/Vox test complete; no deployment

[Full results](items/paladin-weapon-grip/balance/vox-test/README.md): 240 primary
runs, 40 timestep controls and one exact replay all killed Vox. The primary matrix
contains170 distinct trajectories, including70 duplicate 1H skill-control pairs.
Actual 2HS32 versus 1HS230 materially distorts grip comparisons; matched skills
bring the main full-build results closer. Monk attacks dominate, and small weapon
rankings change with timing. Final stat allocation, client shield/toggle acceptance
and the paired release are still open. No live character or content was changed.
Docker's local stale-socket fault is resolved with data/images/volumes preserved.

## 2026-10-27 — Paladin weapon assessment complete; retuning unimplemented

See [quantitative assessment](items/paladin-weapon-grip/balance/assessment/ASSESSMENT.md)
for proposed damage, accuracy, block and support-stat values. Fresh public item
definitions and native cap/damage-bonus calculations support a test candidate;
they do not establish full encounter balance. Maximum shield-AA builds can still
favor 1H damage. Existing numerical code remains rejected, and no gameplay changes
or release occurred in this assessment. The later isolated Vox pilot above is
complete; full release and broader combat/client QA remain pending.

## 2026-10-27 — Balanced Paladin grips and Ascended quest rewards candidate

**Follow-up review: numerical table rejected; do not release.** Comparator viability,
the new Avenger-to-Defender transition and active low-level damage caps require
retuning/validation. Gameplay code remains unchanged by this review. See
`docs/items/paladin-weapon-grip/balance/review-followup.md`.

SoulFire and Fiery Avenger terminal rewards now select their existing Ascended
IDs in the two Hayle scripts and Inte Akera; Fiery Defender quest/forge remain
separate. All ten1H profiles use30delay and reduced damage, preserving fresh live
2H values (local tier values were stale). Actual Lua helper confirms the chain.
Native function diagnostics, restore/toggle tests and paired client checks pass.
Not deployed. The local Docker blocker is resolved and the later isolated Vox
pilot is complete; a release build and broader combat/client QA remain pending.
[Profiles, evidence and release/QA requirements](items/paladin-weapon-grip/balance/README.md).

## 2026-10-27 — Paladin grip client repair candidate

Owner QA found SoulFire still behaved as 2HS and refused a shield after the 1H
message. RoF2 reused a definition cached by item ID. Proxy 0.13.1 preserves the
incoming per-instance definition for all ten supported IDs; the server refreshes
equipped weapon stances. Actual native parser regression, 11 runtime tests,
117 guards, four server test groups and actual client-pair checks pass.
Not deployed. The local Docker socket fault is resolved. The isolated native
experiment does not replace the full repair release build, MariaDB regression
rerun or native client/player acceptance.
[Cause, release requirements and QA](items/paladin-weapon-grip/client-refresh/README.md).

## 2026-10-27 — High Keep rescue confirmed live

The entrance confrontation, temporary guard alarm, compact prison route, zone-wide
dialogue and Osargen escort shipped in the October25 coordinated release. They
remain enabled in the October26 Bazaar/grip runtime. Fresh read-only checks verify
all12 workers, native source pairing, exact rescue schema, revision2026102401,
health and the reviewed map/navigation assets. No rescue runs have started yet;
native route, presentation and balance acceptance remain open. No restart or
deployment was needed for today's approval. [Evidence](dungeons/highkeep-rescue/live-verification-20261027-v3.json)
and [player QA](dungeons/highkeep-rescue/QA.md).

## 2026-10-26 — Bazaar seller panel and Paladin grips deployed for live QA

Owner-authorized main PR345/e43f2d4b and one combined runtime release are verified.
All12zone workers and matching world/shared_memory run the integrated candidate;
51schema/565content checks, fresh stopped backup and102saved-state tables including
all5Bazaar tables pass. Gateway reopened; quests, cache, content and other services
are preserved. Signed client2026102601 publishes the Sell / My Listings tab and
all141assets verify. Wiki20261026-bazaar-grip-v1 verifies all499files.

Post, cancel and collect with the Bazaar buttons after exiting EQ and using launcher
Play. SoulFire, Fiery Avenger and Fiery Defender also gain right-click1HS/2HS grips,
replacing SoulFire's heal click. Retain grip-aware binaries for forward recovery;
never restore old player data. Native rendering, offline buying and weapon-grip
behavior/balance are still owner QA gates. [Release evidence](bazaar/seller-panel/evidence.json),
[Bazaar steps](bazaar/seller-panel/QA.md), [weapon steps](items/paladin-weapon-grip/QA.md).

## 2026-10-26 — Commonlands bazaar deployed for live QA

Owner-approved main PR339/29e4e84b is deployed. Persistent listings and offline
seller credits are enabled in public East Commonlands without a parked trader.
All12 zone workers use84b6b9ff,51schema/565content checks pass,97saved-state tables
passed preservation checks,170existing command permissions remain exact, and a
fresh stopped backup verified. Gateway open; zero detected native/quest/database
errors. Current world, cache, quests and signed client remain paired and unchanged.
RoF2 search/inspect/direct buying and seller/buyer acceptance remain open; owner
will test later. [Deployment](bazaar/deployment/README.md), [exact QA](bazaar/QA.md).
Wiki20261026-commonlands-bazaar-v1 is published:499HTTPS files and security headers
verify, preserving Rogue tome content while publishing coordinated High Keep/Ashen
guidance and bazaar live-testing instructions.

## 2026-10-25 — Coordinated October 24 release deployed

Owner-authorized v2 (main c3823297, source ad7a4206) is live on OVH as of 11:41 UTC: High Keep Raid rescue, aggro/feign cleanup, the Ashen Compact with Everfrost entrance and every-race Warhelm, the Rogue tome lineage and client 2026102402. Receipt PASS: 12 zone workers on the v2 binary, 0 native/quest/database errors, 51 schema/565 content checks, 441-item reward cache, 309,857 items preserved, verified stopped backup, campaign flags enabled, access open. v1 stopped in preflight on a contract race-mask bug, fixed in v2. The disk was 98% full; 1.5 GB of build cache was pruned and about 1.9 GB remains free. In-game acceptance is pending. [Release](releases/october-24-coordinated/README.md) and [exact QA](releases/october-24-coordinated/QA.md).

## 2026-10-24 - Tome learning repaired on main and production

Owner-authorized PR330/main24412152 is deployed. Canonical held-class learning
fixes secondary/third Rogue and caster primaries; failed right-clicks preserve
the original tome. All 12 zone workers, 93 saved-state tables, 577 schema/content
checks, retained client/cache/quest/content and fresh stopped backup verify.
Access is open, with no native/quest/database errors. All 43 native-path tests
pass on Windows/Linux; full zone build and independent review pass. Discipline
levels and AA policy remain unchanged. Wiki20261024-rogue-tomes-v1 verifies all
483 public files, changing only three. Karl's in-game QA is still open.
[Release and exact QA](releases/rogue-tomes-20261024/README.md).

## 2026-10-24 — Ashen Compact prepared, not deployed

The Shadow Knight counterpart to Camil's Vigil has fourteen personal objectives
in a curated Kael expedition, high-difficulty SK-main tuning, isolated campaign
state and one-time Warhelm delivery. Guarded SQL starts disabled. A separate
Classic HE91 client package and an unpublished guide overlay are staged. These
are candidate artifacts; production, client release2026102301 and the published
Hole wiki remain unchanged. [Runbook](quests/warhelm/RUNBOOK.md),
[acceptance checks](quests/warhelm/QA.md), [design](quests/warhelm/SPEC.md).

## 2026-10-24 — High Keep rescue prepared for testing

The candidate adds an entrance confrontation, guard alarm, compact prison route,
zone-wide story dialogue and an Osargen escort back to the entrance. Three waves
attack the prisoner; death/retry preserves defeated bosses, while personal rewards
require extraction. Isolated coordinator/healing, database and bidirectional
navigation checks pass. Full native zone builddad1c575286b2dd4 also passes;
its retained source manifest matches all final changed native files.
Not activated or published; manual navigation, pacing and maximum-legal-power
balance remain open. [Exact QA](dungeons/highkeep-rescue/QA.md) and
[paired installation/recovery](dungeons/highkeep-rescue/RUNBOOK.md).

## 2026-10-24 — Aggro departure/return-home correction in verification

Source candidate fixes stale feign-memory entity IDs after death/departure and
stationary NPC homes after zone-state restore. Shared group/raid XTarget counters,
saved NPC state, corpses, roaming and dungeon progress are preserved by the
scoped changes. Nine Windows checks, three Linux native checks, independent review
and the full isolated zone build pass (zone `c14912b6`). Owner Lower Guk Raid QA
is recorded separately in the release evidence.
The reported bedroom encounter's cause is not proven. No live runtime, database
or client was changed. Main/deployment approval and gameplay acceptance remain
open. [Release](releases/aggro-zone-cleanup-20261024/README.md);
[QA](releases/aggro-zone-cleanup-20261024/QA.md).

## 2026-10-24 — Hole entrance key requirement removed live

Owner-approved PR318/main7f126acb is deployed: Paineel rock10599 now has keyitem=0 and lockpick=0. Fresh full backup verified;398 other doors and native/service lifetimes preserved; health passes. Paineel was unloaded throughout, so its next normal boot reads the update. No restart or client patch. Wiki20261024-hole-keyless-v1 verified all483files;68Linux tests pass. In-game acceptance pending. Evidence: ops/hole-keyless-passage-20261024/deployed.json.

## 2026-10-24 — Keyless Hole passage prepared

The Paineel entrance patch is prepared and SQL-tested, not deployed. Existing live key access remains until authorized activation and supported Paineel static reload. Owner in-game QA and wiki publication remain pending. See [evidence and exact QA](ops/hole-keyless-passage-20261024/README.md).

## 2026-10-23 — Chapterhouse deployed for live testing

Main PR311/c0c9896e and paired production image db570029 are verified. Camil’s
level50 Paladin Vigil uses native Tasks and persistent personal progress. The
four level50–53 bosses, curated rewards, Ember augment, waypoint and Keeper near
Befallen are live. All12workers,45schema/532content and427reward cache checks
pass;309844existing items,player state and signed client2026102301 remain.
The planned waypoint catalog addition was reconciled after a strict guard held
activation; no player snapshot was restored. Public access is open.
Wiki20261023-camil-chapterhouse-v1/all483files verifies. Full encounters, other
maximum-power combinations and owner acceptance remain open.
[Delivery/recovery](quests/camil-chapterhouse/deployment/README.md);
[exact in-game checks](quests/camil-chapterhouse/QA.md).
## 2026-10-24 — Custom Features directory

Published `20261024-wiki-custom-features-v1` over clarity-v2. Features explicitly
groups14 custom systems/adventures, including Raid/Grind and helmet quests, with
guide links and separate unavailable previews. Paladin Vigil remains live testing;
Ashen Compact remains not released. No gameplay, item values or reader changes.
Guarded publication/recovery and HTTPS evidence:
[release](releases/wiki-custom-features-20261024/README.md).

## 2026-10-24 — Wiki clarity

Features, Guides and Change Log now have distinct purposes: major differences,
current instructions, and dated releases/fixes. All24maintained guides and447
generated reward routes reviewed; no gameplay/catalog changes. Responsive and
deep-link verification and separate publication state:
[wiki clarity release](releases/wiki-clarity-20261024/README.md).
Published as `20261024-wiki-clarity-v2`, preserving the live Hole, Chapterhouse,
AA and tool guidance.483public files verify; rollback and private-service
preservation pass. Source merging and gameplay acceptance remain separate.

## 2026-10-23 — Two-AA progression and level-1 controls deployed

Main PR305/00f90e9 and production image5e501da8 are verified. At0% AA,
normal leveling is unchanged and earns two passive AA per level;100% holds
normal XP and earns20AA per input level-equivalent. Partial allocations persist.
Fresh paired binaries, backup,91saved-state tables,1077rules,12zones and
39schema/499content checks passed; gateway reopened. Signed game2026102301
verifies140hosted assets, preserving138. Close the game and use launcher Play.
Wiki20261023-aa-level-v1/all467 and private-guide5files verify over HTTPS.
Owner native control/persistence/reward/balance acceptance remains open.
[Release evidence, matrix and exact QA](releases/aa-level-progression-20261023/README.md).

## 2026-10-22 — Wiki loot finder published

The live finder uses read-only production content to filter current-era
equipment for any held class, with item links to source mobs, zones, locations
and calculated drop rates. The owner requested automatic refresh; a guarded
fifteen-minute service/timer and narrow public JSON route are installed after
explicit approval. Wiki `20261022-loot-finder-v2` serves467verified public files.
The reader preserves the last successful capture after failures and displays its
age. Compression and a disk reserve bound storage; private downloads and all game
service identities are preserved. No game/client changes or gameplay acceptance.
[Evidence and QA](releases/wiki-loot-finder-20261022/README.md),
[installation and rollback](ops/wiki-loot-reader.md).

## 2026-10-22 — Build Lab

The experimental wiki workbench compares A/B stat inputs and gear differences,
spell priorities and resolved abilities, showing DPS, healing, mana and cast
timelines. Model controls and browser tests pass. Full equipment/AA/pet derivation,
native encounter behavior and owner balance acceptance are separate. Publication
state: [Build Lab release](releases/build-lab-20261022/README.md).
Published `20261022-build-lab-v1`; all466HTTPS hashes/security headers and five
private-route denials pass.16Linux recovery checks and pointer rollback pass.

## 2026-10-22 — Interactive wiki interface

The redesigned handbook adds adventure paths, quick search, saved guides and
light/dark reading modes across the existing HTML wiki. Gameplay content, labels,
commands and catalog values remain unchanged. Local verification and publication
receipts: [wiki interface release](releases/wiki-interactive-20261022/README.md).
Published as `20261022-interactive-handbook-v1`: all 465 HTTPS hashes/security
headers and five private-route denials pass; rollback and service preservation
are verified. No gameplay acceptance status changed.


## 2026-10-22 — Hate Keeper relocation deployed

The public Hate Keeper is now in East Commonlands `/loc -1570,-346,3`,
with native Hate routing, correct arrival/journal and private Keeper continuity.
Hate's level46 requirement stays; its status80 gate is removed for public/private
access. Owner-authorized main PR299 and paired production activation are
verified: all12 zones,39 schema/499 content checks, fresh stopped backup and
player/state/cache preservation. Gateway open; no client update. Wiki
`20261022-hate-keeper-confirmed-v1` verifies all466 files over HTTPS. The owner
confirmed the Keeper relocation, visibility and Hate travel behavior. Broader
dungeon balance/full-clear QA remains open separately.
[Release and exact in-game checks](ops/hate-keeper-commonlands-20261022/README.md).
## 2026-10-22 — All Classic dungeon options and MAGIC rewards deployed

All 21 Classic combat dungeons, including Fear, Hate and Sky, now offer Raid,
Grind, Enter, Join, Status, Claim Rewards and Reset. The 14 additions have 42
unique designs in Polished and Ascended versions; all 414 dungeon reward
definitions are MAGIC. Existing reward identities and other stats remain.
Planar relics include level-46 equipped utility clicks with shared family reuse.
Main PR293/3af85bb and the paired live deployment are verified. Owner gameplay
and balance acceptance remain open.

Fresh backup, exact state/content/cache preservation and all12 workers verified.
Current client2204 and quest-tier behavior retained. Wiki465-file publication
verified. [Deployment, recovery and QA](dungeons/classic-rewards-20261022/deployment/README.md).

## Quest ingredient qualities - October22 deployed for live QA

Owner-authorized PR290 (`c66df0e`) is on main and the paired zone/seven-file
release is installed. All12 zones match6da991b6; gateway access is open. Normal
quest requirements accept Polished, Exalted and Ascended family variants in
shared hand-ins and task Deliver. Shakrn accepts Polished Aviak Charm plus two
Star Rubies for the current Ascended Crafted Gauntlets604178 reward. Five older
Temple quests now share native matching; Kurron preserves its full-coin refund.
Fresh stopped backup and47 player/28 custom tables,14 content tables,8133 other
runtime files, current caches/world/client all verified. No client update.
Wiki20261022-quest-tiers-v1 verifies465 public files. Owner gameplay acceptance
remains open: [QA](releases/quest-tier-handins-20261022/QA.md),
[deployment and recovery](releases/quest-tier-handins-20261022/deployment/README.md).


## October 22 — Ascended class armor deployed; Palwar corrected

Owner-authorized main PR285 (`7f97288`) is deployed. Eleven quest files now grant
37 Ascended rewards across Crafted, Lambent, Darkforge, Ivy Etched and Totemic,
with Normal/Ascended Darkforge epic compatibility. Twelve aggregate Quest reload
acknowledgments were observed; world/zone lifetimes and all five services stayed
unchanged. Palwar was offline under an admission hold: only the three affected
item IDs changed, preserving every other inventory field. Logins are reopened.
Native fresh-hand-in, inspection/relog and broader balance acceptance remain open.
[Release evidence and recovery](releases/quest-armor-20261022/deployment/README.md).

## Classic robe waist gap - owner confirmed fixed, October 22

The owner rejected game 2203: the waist gap persisted standing and moving, with
installed archive hashes confirmed. Native skinning replaced earlier torso bone
assignments when the skirt repeated the same bone. PR291/main `42603ee` and signed
**2026102204** group each bone once. Actual x86 DirectX checks reproduce 432 lost
assignments in the old 16 model registrations and retain every corrected vertex.
All 140 hosted client files, signature and the existing proxy/catalog 0.11.1 pair
verify; the other 138 descriptors and waypoint assets remain. This client release
performed no runtime restart or SQL change. The owner replied **"Fixed"** after
the 2204 recheck instructions. The reported waist issue is closed; broader
race/dye/animation/observer regression coverage remains separately tracked.
Fully exit EverQuest and use normal launcher Play; observers must also update.
[Proof, delivery, recovery and exact recheck](releases/classic-robes-20261022/native-skinning/README.md).

## 2026-10-22 — Waypoint crystals deployed for live QA

The owner authorized “Merge to main and server” and confirmed EverQuest was
fully closed. Main PR280 (`f293626`) and signed game **2026102202** are deployed.
The complete signed 140-file client inventory, actual DLL/catalog pairing and
all HTTPS hashes verify; 135 prior descriptors, including Classic robes, are
preserved. Quest activation verified zero clients, the exact committed LF hash,
12 aggregate reload acknowledgments and signal20261022. Login admissions were
restored; world/all12 zone lifetimes, five services and Keeper quest are unchanged.
No database write, native restart, repop or saved-state rewrite was needed.

Wiki20261022-waypoint-crystal-v1 is published with all465 public files verified.

Fully close EverQuest and use normal launcher Play before testing. Crystal/label
appearance, particles low/off, both model modes and discovery/recall still need
owner in-game acceptance. Locations and earned progress are unchanged.

[Deployment, recovery and exact QA](ops/waypoint-crystal-20261022/README.md).

## 2026-10-22 — All-dungeon Keeper correction deployed for live QA

An all-seven audit found four more exact waypoint overlaps: Unrest, Najena,
Permafrost and Nagafen's Lair. The shared quest now separates these four by 15
units, retaining Befallen's correction and the already-separate High Keep and
Cazic-Thule poses. Geometry, 52 Keeper/16 waypoint/10 recovery assertions and 8
operator tests pass. Main PR274 is deployed without restart; visible QA is untested. See
[full audit, positions and QA](ops/dungeon-keeper-visibility-20261022/README.md).

Wiki `20261022-dungeon-keepers-v1` publishes all seven locations; all 465 public
files verify. No visible resolution is accepted yet.

## Befallen Keeper visibility — deployed for live QA, October 22

The owner reports a targetable but invisible Keeper. Fresh production inspection
confirms exact overlap with the waypoint. A scoped quest correction separates the
eye by 15 units; geometry and 46 regression assertions pass. Main PR272 is deployed without restart;
the cause of invisibility and rendering acceptance remain open until live QA.
[Evidence, activation and QA](ops/befallen-keeper-visibility-20261022/README.md).

Wiki `20261022-befallen-keeper-v1` publishes the placement and open visual QA;
waypoint, dungeon progress, native processes and client remain unchanged.

## 2026-10-21 - AA million-point release deployed for live QA
Main PR268/e64f502 and the authorized production rollout are complete. AA costs
1,000,000 XP per point; 10% passive earning, earned points, purchases and raw
partial XP are preserved. Goldwind's paid XP package is retired in Commonlands
and its legacy PoK script. Matron Restora's free ordinary buffs remain.
XP boosts retain positive durations; stale nonexpiring finite-duration copies
receive the minimum countdown when loaded and fade as unsuspended timers run.

The paired zone/rule/quest release passed all 12 zone checks and reopened access.
Current zone SHA starts 5dd5a655; world, client and caches remain paired/unchanged.
Two capacity preflight holds and normal seven-day expiry of 485 non-corpse NPC
cache rows were diagnosed with original receipts retained. A fresh stopped
backup preceded the final restart; all other player/custom state was preserved.
Wiki20261021-aa-million-v1 and the matching private guide verify all 465/5 files.
Owner gameplay/balance acceptance remains open; exact QA and evidence:
docs/releases/aa-pacing-million-20261021/README.md.

## 2026-10-21
### Earlier 40,000-XP trial — superseded by the million-point release
- Deployed AA:ExpPerPoint 4,000 -> 40,000 after the owner reported points arriving
  too quickly. Retain 10% passive, normal leveling, earned points and purchases.
- Guarded forward/inverse SQL and native conversion checks accompany exact QA.
  Raw partial XP remains; its percentage drops with the larger denominator.
- THJ research has player earning reports, no verified raw XP/point constant.
  Main PR262 and production activation verified October 21 at 09:28 UTC; all 465 wiki and five private guide files verify. Owner gameplay QA remains pending. See
  docs/ops/aa-point-cost-40000-20261021/README.md.


## THJ behavior and stock gear — October 19, deployed for live testing

PR256 promoted the reviewed test release to main7104c6b. Paired world/zone/cache
loader, three guarded content components, fresh target caches and signed
client2026101902 are installed. All138 hosted client assets and465 wiki files
verify. Access is open and game/database are healthy. Classic50 and209 starter
families remain; 1845 AA ranks/489 families and143332 tier definitions are active.

A pre-write database memory-limit restart was diagnosed with unchanged content
and earned state, then recovered from a fresh backup. Native seven-day expiry of
1113 non-corpse NPC cache rows was independently authenticated. All other player/
custom state is preserved; no player snapshot was restored. Original holds remain
in the release evidence. Owner gameplay/balance acceptance remains pending.
[Deployment and recovery](releases/thj-behaviors-20261019/deployment/README.md),
[clean changes](releases/thj-behaviors-20261019/CHANGELIST.md),
[exact live QA](releases/thj-behaviors-20261019/QA.md).

## All-class AA update — October19 deployed for live testing

Owner-authorized main promotion PR250 and OVH activation are complete. All16
classes received75 new lines and111 expanded lines; Druid also gains Healing
Boon access. The catalog has1,836 ranks/483 families, with no removals. Existing
earned ranks, costs, prerequisites, pet/WPM ceilings and Classic50 remain.
Native effects are retained; documented custom THJ differences remain open.

All12 zones match the reviewed binary;47 player and28 custom/timer tables,
rules, caches, quests and client2026101901 are preserved. Fresh stopped backup
integrity and all138 client asset hashes pass. Game/gateway are healthy and
open. Wiki20261019-all-class-aa-v1 verifies465 public files and private-route
protections. Owner AA gameplay and balance acceptance remain pending.
[Full class list](releases/thj-all-class-aa-20261019/CHANGELIST.md),
[deployment evidence](releases/thj-all-class-aa-20261019/deployment/README.md),
[exact owner QA](releases/thj-all-class-aa-20261019/QA.md). Reconnect and turn
Recommended AA off before browsing the expanded catalog.

## Client Play incident — October 19; repair published, Play confirmed

Owner reports runtime health contract mismatch on this PC and others. Signed
game2026101802 contains proxy0.11.0 but a0.10.0 catalog; delivery hashes alone
missed the incompatible pair. Published signed2026101901 replaces only the catalog.
All137 other assets/URLs remain exact; no server restart or new desktop is needed.
Regression, recorded-health replay, full Go suite and publisher recovery tests
pass. [Repair evidence and exact owner QA](releases/client-contract-20261019/README.md).
The prior release's hash verification is not evidence of successful native Play.
Owner-requested main promotion completed via PR241 at16bfe18. The subsequent
explicitly authorized publication verifies all138 HTTPS assets with shipped trust
and matching DLL/catalog. Wiki20261019-client-contract-v1 verifies all465 files;
all five services, private downloads and config remain unchanged. Reopen the
normal launcher and press Play for the repair. In response to that check the
owner replied “Confirmed.” on October19, resolving the reported Play blocker
on their PC. Character/inventory/settings, repeat launch and another player's
result remain open; see the scoped `owner-confirmation.json`.

## Combined THJ item/spell and pet/WPM — deployed October 18, live QA open

Owner-authorized main promotion and OVH activation are complete. PR235 merged
the tested candidate at1039fdd. All12 zone processes and paired world/cache-loader
match the reviewed build; signed client2026101802/proxy0.11.0 verifies all138 files.
Classic level50, existing era/vendor gates and prior travel assets are preserved.
A fresh stopped backup and 46 player/28 custom-table receipts verify
preservation without restoring player state. Ten ordered migrations and matching
caches are installed. World normalized three rule descriptions on first boot;
an exact reviewed forward resume retained all values, content and owned state.
Rule recovery scripts now use compiled descriptions and pass disable/enable/reapply.

The release covers131 observed Ascended targets,1393 changed existing definitions,
modest starter progression, additive direct SD, half-SD ordinary ticks, direct
heroic INT/WIS and the integrated pet/WPM equipment, AA and melee changes.
165 unique regression/migration tests and47 native scenarios remain the gameplay
source evidence; deployment tests and whole-content rehearsal are additional.
WPM shield burst, caster spell-rank/mana choices and pet contribution need owner
testing. Level65/PoP and389 additional merchant entries remain staged.
Wiki20261018-thj-parity-v1 publishes15 updated guides; all465 public files verify.
[Deployment receipts and recovery](releases/thj-parity-20261018/deployment/README.md),
[exact owner QA](releases/thj-parity-20261018/QA.md) and
[measured balance limits](releases/thj-parity-20261018/COMPARISON.md).

## October 18 ordinary loot rates - live

Activated at 2:36 p.m. Eastern: 20% Polished / 5% Exalted / 1% Ascended per eligible ordinary equipment/bag drop. Global rules reload verified in world and all 12 workers without a restart; other rules preserved. Player balance acceptance remains open. Quest guarantee is design-only. [Evidence](ops/loot-quality-rates-20261018/README.md).



## Reforging default colors — reported combine confirmed October 18

The Reforging Box and zoneforge accept an item's built-in color while rejecting
different nonzero dye colors. The default-color failure and 61 regression cases
are covered; all twelve production zones match the new binary. Access is open,
with player/custom state, cooldown migration, cache and current client preserved.
No client update is required for this fix. Palwar's three Normal Daggers of Marnek
now combine successfully, confirmed by the owner. Relog persistence, genuine dye
rejection and other input/tier checks remain unconfirmed.
Wiki `20261018-reforge-colors-v1` publishes the combined cooldown/travel/forging
guidance; all465 public files verify.
[Evidence and exact QA](releases/reforge-colors-20261018/README.md).


## Cooldown identities — deployed October 18, live QA open

PR223 is merged to main and OVH runs the verified correction for the 165
activated AA families, including Rampage and Purify Body, unlinked items and
discipline storage. The stopped conversion and forward/reverse rehearsal passed;
all original saved deadlines were preserved. All twelve zone hashes, schema
receipt, player/custom state and retained catalog/cache/client assets verify.
Access is open with zero restarts or detected native/quest/SQL errors; owner
gameplay QA remains open. Keep the existing proxy0.10.0; concurrent
client2026101801 retains all106 prior assets and adds32 Classic zone assets. Content-level
Harmshield/Cannibalize, Battle Cry/Throw Stone and generic skill sharing remain open.
[Evidence, migration, limits and QA](releases/cooldown-identities-20261017/README.md).

## October 18, 2026 — Classic travel client repair

Signed game 2026101801 published (138 managed assets; 106 existing preserved, 32 added). Terrain/object coverage spans 17 audited Classic travel destinations; not the whole RoF2 installation. Owner confirmed Karl’s West Commonlands zoning issue resolved on October 18; broader destination QA remains open. No server restart. See [release evidence](releases/client-zone-validation-20261018/README.md).

## October 17 progression, combat and crafting — release confirmed October 18

PR #220 merged to main and deployed the matching full zone build with
proxy 0.10.0 / signed game 2026101702. Recommended AA is optional; passive AA is 10%.
Six Monk attacks have separate reuse, duration arithmetic is corrected, normal
death has no EXP loss, existing stacks support at least 100, and the Reforging Box
accepts 3 Normal/Base copies while higher recipes need 4. No new AA family/rank
unlock or shared timer identity redesign is included.

All 12 zone hashes, health, the full item cache, 46 player and 26 custom/timer tables
and all 106 signed hosted assets verify. Existing market startup rotated once;
the bounded reconciliation preserved trade history and every other player record.
Access is open. Wiki and private guide are published; patcher notes list 10 changes.
The owner replied "Confirmed" on October 18 to this release report; individual
native UI/gameplay scenarios and balance measurements were not enumerated.
The later cooldown identity, client and reforging releases above supersede the
October 17 runtime/client baseline and retain their separate QA boundaries.
[Release, confirmation and exact checks](releases/october-17-2026/README.md).

## Idle-zone restart correction — activated October 17

Production default `Zone:KillProcessOnDynamicShutdown=false` now covers all
zone rulesets through default inheritance; no alternate override exists.
World and all twelve workers completed the global reload at 14:47 UTC, with
all native lifetimes and service identities preserved. Three retained incidents
showed orderly idle shutdowns triggering whole-game restarts. Normal timer-driven
unload and player-continuity acceptance remain pending.
[Correction evidence and exact QA](ops/dynamic-zone-worker-lifetime-20261017/README.md).

## Dungeon patcher announcement — published October 17

Signed patch 2026101701 introduces Raid & Grind in Latest update with eleven
bullets covering the dungeon launch, rewards and boss journal. All 106 client
file records, prior notes and launcher compatibility are preserved. Automated
manifest, publisher and browser layout checks pass. The signed notes channel is
published and its signature/all 106 hosted assets verify; installed desktop
confirmation remains pending. No gameplay restart was needed.
[Release evidence and player check](releases/dungeon-patcher-20261017/README.md).
## Raid and Grind dungeons — deployed for live QA October 16

The [dungeon release](dungeons/README.md) adds seven dungeon modes, 52 explicit
objectives, 330 reward definitions, private Classic Cazic-Thule and durable
UUID-based progress/corpse/reward recovery. Guarded installation/enablement and
concurrent allocation, enrollment, reset and duplicate-receipt checks pass in
an isolated local database. Native policy/credit/spawn and inventory/corpse
adapter checks are separate from the [fourteen-mode in-game QA](dungeons/QA.md).
Owner-authorized main promotion and OVH deployment are complete. All twelve
zone workers and world match the paired build, revision 2026101601 is enabled,
and access is open. The regenerated cache preserves 309,410 old items and adds
330; stopped checks preserve 47 player and 11 existing custom tables. Signed
client 2026101501 remains unchanged. The initial preflight DB memory-limit
restart recovered before feature SQL; its cause and correction are recorded in
[deployment evidence](dungeons/deployment/README.md). CT terrain/path validation,
level-50 Vox/Nagafen balance and full owner acceptance remain pending. On October
16, Palwar confirmed Keeper selection, Raid entry and a named kill. The Tasks
objectives were blank despite retained ledger credit. The [journal repair](dungeons/journal-repair/README.md)
is on main and deployed after the explicitly authorized restart. All 12 zone
workers match the candidate; cache and stopped player/run preservation checks
pass. The owner replied "Confirmed" after the Befallen journal retest instructions,
closing the reported display issue. Full-clear rewards remain unconfirmed. Existing
unmanaged instances retain their legacy behavior. The public [Raid & Grind guide](https://wiki.nightcapgame.org/dungeon-modes.html)
is published as `20261016-dungeon-journal-v1`; all 465 public hashes and preservation
checks pass. [Publication evidence](dungeons/wiki-publication/README.md) is
separate from pending gameplay acceptance.

## Equipment race policy — deployed for live QA October 16

The [equipment race fix](releases/equipment-race-policy-20261016/README.md) is
merged in PR #204 and deployed after the authorized server restart. Class match
now allows every playable race for ordinary wearable items and augments;
non-player definitions and other equipment restrictions remain. The full
309,410-item production cache comparison preserves every other field, 47 player
and 11 custom tables, current content/rules/quests and signed client 2026101501.
All 12 zones retain the latest AA-duration fix, with zero new restarts/detected
errors; access is open. Bronze Knuckles remains primary-only. Native, cache and
37 operator controls pass; live Bronze Knuckles/inspection/relog QA is pending.

## Multiclass equipment and inspection — published for live QA October 16

The [equipment correction](releases/multiclass-equipment-20261015/README.md) fixes
Forged Javelin placement for Paladin/Warrior/Monk and unheld equipment appearing
green. Proxy 0.9.1-dev uses current held classes in cursor and inspection paths;
native restrictions and canonical scroll access remain. Native regressions,
scope coverage, x86 builds, full Go suite and catalog checks pass. PR #202 merged;
signed release **2026101501** verifies all 106 hosted assets and the production
signature. Only DLL/catalog changed; all five services are unchanged. The owner
confirms javelin use in the follow-up; broader live gameplay QA remains pending.
No server/DB change in that client release.

## Temporary AA buffs — deployed for live QA October 16

Killing Spree and related activated/proc/recourse buffs now bypass blanket
player/pet permanence in the deployed fix. Native positive timers remain unchanged;
affected saved permanent sentinels receive one remaining tick. Ordinary blessings
retain permanence. All 30 focused checks, full retained-source zone link and
read-only production content verification pass. Owner-authorized main/OVH
rollout and 33 recovery checks pass: all 12 zones match the new binary, with zero
restarts/detected errors and access open. Player/custom data, quests, rules and
signed client 2026101501 are preserved. Owner gameplay QA remains open. See the
[release evidence and exact QA](releases/aa-temporary-buffs-20261015/README.md).

## Stacked tradeskills and Craft All — deployed for live QA October 13

Owner-authorized PR #200 is on main and OVH with signed game release **2026101304**
and proxy **0.9.0-dev**. Material stacks retain leftovers; Craft All repeats the
selected recipe with native requirements, outcomes and output placement. All 12
zones and 106 hosted signed assets verify, with zero candidate restarts/detected
errors. Closed-access checks preserved 47 player / 11 custom tables, current
rules/content/quests and other binaries, including the divine-summon loader.
Player access is open. Close EQ and use launcher Play. Owner gameplay and visual
acceptance remain pending. [Behavior, evidence, recovery and exact QA](tradeskills/README.md).

## Unrest waypoint — entrance relocation deployed October 13

Live inspection found the portal/recall 921 units from the floating-eye Keeper.
Owner-approved PR #198 moved the waypoint and recall to `/loc -38,52,3`, preserving
player discoveries and unrelated saved state. All 68 local checks, independent
review, fresh full-backup restore/forward/inverse rehearsal and closed-access
preservation checks pass. The current runtime/client pairing is unchanged; all
12 zones are healthy and access is open. Owner portal/discovery/recall QA remains
pending. [Cause, production evidence and QA](ops/unrest-waypoint-20261013/README.md).

## Divine summoned weapons — deployed October 13

Owner-approved PR #197 is on main and live. Existing Paladin/Cleric hammer spells
already select Ascended definitions; the new item loader closes their FreeTrade
resale loophole without changing combat or spell access. All 44 definitions have
zero resale; every other byte in the 309,410-item cache is preserved. Native
forward/rollback rehearsal passed. Preserved 47 player / 11 custom tables and
current native binaries; all 12 zones are healthy and player access is open.
No client update is needed. In-game balance and visual acceptance remain pending.
[Scope, evidence and exact QA](releases/divine-summons-20261013/README.md).

## Passive AA — 10% deployed October 17

Owner-requested passive AA decreased from 20% to **10%** at 15:09 UTC. Normal
leveling XP, full AA focus, 4,000 XP per point and existing earned progress remain.
World and all 12 zones reloaded rules with unchanged processes and healthy services.
157 native harness and nine operation checks pass; owner gameplay/pacing QA is
pending. Catalog review recommends additional choices but enables no new AAs.
[Evidence, analysis, recovery and exact QA](ops/passive-aa-ten-20261017/README.md).
Wiki/player-site content is updated locally; public publication remains pending.

## Relaxed tradeskill workshop — deployed October 13

Owner-approved PRs #194/#195 are on main and live. Twenty-five NPCs form looser
crafting groups and a buffer-side service nook for the Chronicler, Bartholomew
and Tessa. Six stations and three native ornaments complete the layout. Exact
production afterimages, preserved player/content/runtime/public fingerprints,
full-backup restore and forward/rollback rehearsal pass. All 12 zones are healthy.
No client update is needed. Owner in-game appearance and interaction QA remains
pending. [Evidence, layout and exact QA](releases/tunnel-cozy-20261013/README.md).

## October 13 class AA expansion — deployed for OVH QA

The [26-line implementation and Triple Backstab repair](releases/aa-class-ranks-20261013/README.md)
is live on all 12 OVH zones. All 1,051 ranks remain available at level 1;
47 player and 11 custom tables were preserved, including purchases and points.
Native/policy, independent review and runtime checks pass. Signed notes 2026101303
are published; the signature and all 105 hosted files verify. All 12 AA zone
hashes were rechecked after separate tunnel maintenance restarted the runtime.
Gameplay acceptance remains pending; main was not promoted.

## October 13 class AA rank audit — implemented above

The [class-rank re-audit](audits/aa-class-ranks-20261013/README.md) recommends
Slay Undead 9 and deeper progression in 25 other lines, preserving level-1 access.
The target catalog adds 110 ranks. The implementation above repairs and tests
Triple Backstab's native level-55 activation gate for earned AA bonuses at any
level. The audit remains historical recommendation evidence; encounter balance
and THJ's exact Slay cap remain unverified.

## October 13 AA correction: level-1 access

Owner QA rejected the initial AA level gates. The correction opens all allowed ranks at creation and retains purchases. [Correction and QA](releases/aa-tbs-level1-20261013/README.md); live on OVH with all 12 zones verified and 239 purchases preserved. Signed notes release 2026101302 is published. Owner acceptance remains pending. The earlier small starter-list policy is superseded, not accepted.

## Earlier AA staging candidate — rejected in owner QA

The initial small starter list and character-level gates are superseded by the correction above. Historical deployment/preservation evidence remains in [the original receipt](releases/aa-tbs-20261013/README.md).

## Multiclass skills — corrective release deployed

Owner-approved PR #191 is merged to main and deployed with signed game release
**2026101301** / proxy **0.8.3-dev**. It fixes missed native purchase/offhand gates
and retained primary-only server skill progression/empty-fist checks. All 126
zone objects were rebuilt; all 12 running zones and 105 hosted client assets
verify. Preserved 47 player / 11 custom tables, zero new restarts/detected errors.
No skill/point/coin grants or cap rewrites. Close EQ and use launcher Play.
Owner confirmed the reported Palwar issue **resolved** on October 13, 2026.
Individual control/relog QA steps were not separately enumerated.
[Cause, deployment, recovery and exact QA](releases/multiclass-skills-20261013/README.md).

## Launcher patch summaries — published October 12

The patcher now presents concise Feature/Bug fix summaries for the latest signed
release and expandable previous patches, including during updates. Five recent
client releases are curated in `eq-launcher/patch-notes.json`. Go regressions,
desktop compilation, frontend build and 11 Chrome UI tests pass; rendered
patching layout was inspected. Owner-approved PR #186 is on main. Signed desktop
0.6.0/channel 2026101201 and game 2026101202 are hosted; all 105 client assets,
starter ZIP, guide and running services were preserved. Close EQ and the launcher,
then reopen the normal shortcut. Native player acceptance remains pending.
[Evidence, recovery and QA](releases/launcher-patch-history-20261012/README.md).

## Early spell scribing — deployed October 12

PR #185 is on main and live on OVH with signed game release **2026101203**.
Selected-class scrolls can enter the spellbook before their required level;
gem memorization and casting retain canonical levels. All 12 running zones
match, player/custom tables and rules/content were preserved, and the gateway
is open with zero new restarts or detected errors. Public HTTPS verifies the
signature and all 105 client files. Only DLL/catalog changed; launcher 0.6.0,
existing patch history and all other assets were preserved. Compiled regressions,
client/runtime and Go tests, 76 patch checks and independent reviews pass.
Owner scribe/relog/gem gameplay acceptance remains pending.
[Deployment, recovery and exact QA](releases/early-spell-scribing-20261012/README.md).

## Sell-all supply protection — deployed October 12

Owner-approved PR #183 is on main and live on OVH. `#sellall` and the merchant
Sell All button preserve food, drink, spell reagents such as Bone Chips, and
casting focus items in carried slots and bags. Existing loot payouts remain.
The compiled command passes 33 checks, seven existing resale/upgrade tests pass,
and eight recovery tests pass. All 12 running zone hashes match; gateway access
is open with zero new restarts or detected native/quest/database errors. A fresh
verified backup and closed-gateway player/content/rule preservation checks passed.
No client update is needed. Real inventory, payout and relog acceptance remains
owner in-game QA. [Deployment, recovery and exact QA](ops/sellall-supplies-20261012/README.md).


## Merchant Sell All button — resolved October 13

Owner confirmed the merchant button resolved on October 13. Owner-approved
PR #182 is on main. Initial signed client release 2026101201 added a
Sell All button to the shared merchant window, invoking the existing server
command. All 105 host files verified; 101 existing assets, all five services,
the desktop channel and starter were preserved. Close EQ and use launcher Play
to update. The owner confirmation closes this button issue; the checklist
remains available for regression testing.
[Evidence, recovery and exact QA](releases/merchant-sell-all-20261012.md).

## Instance Keeper and waypoint visuals — resolved October 13

Permafrost player QA confirmed the waypoint portal is visible and functional;
the remaining human was the separate Instance Keeper. PR #181 gives all seven
custom dungeon Keepers a small floating-eye appearance, preserving instance
controls and the portal. All 29 Perl assertions pass. Quest hashes, 12 completed
reloads, process continuity and service health were verified. No client update
or restart was needed. On October 13 the owner confirmed the reported visual
issue resolved after the Permafrost follow-up; this closes its acceptance gate.
The reply does not separately attest every zone or optional QA case.
[Evidence, rollback and exact QA](ops/keeper-visuals-20261012/README.md).

## Remove all item LORE - deployed October 12

Owner-approved PR #180 is on main and Items:DisableLore=true is live on OVH.
All 309,410 cached definitions have no LORE flag/group, including the 160,783
previously restricted definitions. All other item bytes, 46 player-state tables
and 11 custom tables were preserved. Fresh backup, all 12 zone hashes and
follow-up health checks passed; access is open. No client update is needed.
Manual combine/duplicate-equipment balance QA remains pending.
[Evidence and exact QA](releases/remove-item-lore-20261012/README.md).

## Character boost correction — deployed October 12

Owner-approved PR #177 is on main and the updated production GM is running.
Darthy is restored to level50 with165592026XP and250 training points, retaining
his earned XP and crediting225 omitted training points. Fresh backup, ten data
preservation hashes and post-restart checks passed. All services are running;
world/all 12 zones preserve the existing item-upgrade release. Actual client kill,
zone and relog acceptance remain pending. [Evidence and exact QA](ops/darthy-boost-20261012/README.md).

## Reusable item upgrades — deployed for live QA, October 12

Owner-approved PR #171 is merged into main and deployed. Artisan Veyra supplies the
free reusable box in the East Commonlands tunnel: four Polished copies become
one Exalted item, and four Exalted copies become one top-tier item. The complete
zone build and verified local deployment bundle pass, along with native inventory
regressions, 28 disposable database checks, quest and packaging tests. The fresh
backup and eight rollout recovery tests passed. The gateway is open, all 12 zone
processes match the release, and the new runtime has zero restarts or detected
native/quest/database errors. All 47 player-state tables, nine existing custom
tables and unrelated cached items passed preservation checks. Revision 2026101201
is enabled. Real client Combine, NPC appearance and balance acceptance remain
pending; deployment approval is not manual acceptance.
[Evidence, activation and rollback](releases/item-upgrades-20261012/README.md) ·
[Exact in-game QA](releases/item-upgrades-20261012/QA.md).

## Pet summon client crash — resolved October 12

Owner-approved PR #166 is merged into main. Signed client release 2026101101
preserves registers required by RoF2 when a pet arrives, addressing Darthy's
recorded crash. All 104 hosted files and the production signature verify;
runtime, ABI regression and 13 publisher recovery checks pass. No game restart
was needed. The owner confirmed the reported crash resolved on October 12.
Players receive the fix through the launcher. [Diagnosis, publication evidence and exact QA](ops/darthy-pet-crash-20261011.md).

## Waypoint portal visuals — deployed October 11

Owner-approved PR #163 is on main and live on OVH. Waypoint markers now apply
the stock portal effect over an invisible actor; the overlapping Instance Keeper
in Befallen remains available. All 24 automated checks passed. The quest hash
matches main, all 12 zone workers reloaded without reported quest errors, and
native processes were not restarted. No client update is needed. The owner
confirmed Permafrost portal visibility/function October 12 and the combined
visual issue resolved October 13 after the Keeper follow-up. Detailed optional
QA cases are not individually attested by that reply.
[Deployment, rollback and exact QA](ops/waypoint-visuals-20261011/README.md).

## Food and drink requirements — removed October 11

Owner-approved PR #162 is merged and live on OVH. Hunger/thirst penalties and
depletion are removed; nutrition packets stay full and eating/drinking requests
preserve inventory. Optional item bonuses remain. The full build, 349 compiled
regressions, eight rollout tests and all 12 running zone hashes passed. Player
access is open; saved-data checks and follow-up health checks passed. No client
update is needed. Native warning rendering remains owner acceptance.
[Deployment, recovery and exact QA](ops/food-drink-removal-20261011/README.md).

## Advanced loot stock images — published October 10

Owner-approved PR #151 is merged to main. Signed client release 2026101001
(proxy 0.8.0-dev) publishes the stock item icons, matching patch catalog and
Pet Info XML. Server verification covers all 104 files; no game service restart
was needed. Restart EQ and use launcher Play. Native visual acceptance remains
pending; [exact QA and release evidence](releases/advanced-loot/STOCK-ICONS.md).

## Production GM controls — activated October 10

The owner-local GM UI now reads OVH production over SSH and retains character,
account, rule, progression, vendor and client-setting controls. It adds player
access codes, verified password resets, maintenance/recovery and action history.
Owner-approved PR #143 is merged to main. Production GM writes and the two support
tables are active, with a verified private database backup. The registry now holds
the two owner-requested player codes, and the credential gateway is active. Password
resets and existing GM controls are available; offline edits require maintenance.
Era activation remains governed by committed era.json and catalog review.
[Entry point, evidence and exact QA](ops/production-gm-20261010.md).

## Player access independent of changing IPs — activated October 11

Signed desktop0.5.0/release2026101001 and the credential gateway are live. Owner and
Joe codes were issued privately. Cloudflare exempts only native GET/HEAD routes
from its player-IP check; both real codes passed public TLS WebSocket/native UDP
checks from an unlisted address, and invalid codes fail. Downloads and service
health passed. Joe's Windows login, remembered code and changed-network acceptance
remain open. [Activation and recovery](ops/player-access-20261011.md) and
[exact player QA](../deploy/production/PLAYER-ACCESS.md#exact-player-qa).

Updated October 11, 2026. This is the current status index; dated studies and
QA reports preserve their original evidence and are not live-state promises.

## Local NPC Admin utility

[NPC Admin](../eq-npc-admin/README.md) runs locally on port 3100 and supports
NPC/spawn, loot and merchant drafts, isolated Git content branches, and guarded
selected-target apply/rollback. Local PEQ compatibility was inspected read-only;
writes were rehearsed in a disposable MariaDB, including browser apply/rollback.
No hosted deployment or live NPC content change is recorded by this release.
Activation and owner in-game acceptance remain separate in its [QA guide](../eq-npc-admin/QA.md).

Zone maps now read the locally configured client map folder, with pan/zoom,
height filtering and current/staged spawn markers. October verification used read-only NPC queries over the local SSH tunnel. No game runtime
restart or live content write accompanies the map feature. Details: [phase 48](milestones/phase-48-npc-admin-report.md).

## NPC-targeted heals deployed for live QA

Owner-authorized PR #139 is on main and deployed to OVH. Player heals aimed at
NPCs resolve to the caster while retaining the combat target. The fresh build,
99 compiled regressions, five rollout tests and all twelve zone process hashes
pass. Saved player/custom data, rules, content and client assets are preserved;
access is open and follow-up health checks pass. In-game HP/animation acceptance
remains pending. No client update is required.
[Deployment, recovery and exact QA](ops/npc-heal-self-20261009/README.md).

## Crushbone entrance waypoint deployed

Published to main and deployed to OVH on October 11. The marker, saved marker
state and recall destination now use the entrance safe point
(`/loc -644, 158, 4`). Eight tests, three live transaction/rollback rehearsals,
exact database comparisons and service/12-worker health checks passed.
In-game grounding, discovery and recall acceptance remains pending.
[Deployment, rollback and exact QA](ops/crushbone-waypoint-20261009/README.md).
Updated October 16, 2026. This is the current status index; dated studies and
QA reports preserve their original evidence and are not live-state promises.

## Official public wiki live

[Features](https://wiki.nightcapgame.org/features.html) explains 17 major departures
from Classic. The October 16 refresh adds upgrade/Craft All guides and reconciles
current behavior across 457 pages, including 432 generated item/zone pages.
Release `20261016-features-v1` passes all 464 public hashes/header checks and
rollback rehearsal. Current access behavior, private downloads and all five service
identities/start times are preserved. Every Nightcap change now requires a
whole-wiki impact review; source-drift detection and the installed skill carry
the maintenance contract. [Evidence and recovery](releases/wiki-features-20261016/README.md).

## Classic zone hunt and forge deployed for live QA

Owner-authorized PR #132 is on main and deployed to OVH. Forty-eight audited
Classic combat zones now have independent 0.5% augment/gear rolls, four qualities,
six-location augment support and atomic three-copy upgrades with `#zoneforge`.
Eight access-check zones stay disabled; cities/hubs stay reserved. All 448 item
definitions and 2,290 socket edits passed exact checks. Five hardened native
binaries, twelve healthy zones, full item-cache checks and closed-gateway
player/content/receipt preservation passed. The private player guide includes
the 48-zone catalog and current mechanics. Client/socket/encounter acceptance
remains open. [Deployment and recovery](releases/zone-loot-20261009/PRODUCTION.md)
and [exact owner QA](releases/zone-loot-20261009/QA.md).

## Advanced loot row controls deployed for live QA

Always Loot/Never Loot toggles are directly on each main-page item row, and a
confirmed empty loot queue closes the window. Owner-authorized PR #129 is on
main, and signed release 2026100901 / proxy 0.7.8-dev is published. Client build,
controller/runtime/layout, packaging and publication-recovery checks pass.
The other 101 assets and game services are preserved. Fully exit EverQuest and
click Play to update. Native rendering/gameplay QA remains pending.
[Scope, deployment evidence and exact QA](releases/advanced-loot/ROW-CONTROLS.md).

## Throw Stone deployed for live QA

Throw Stone now adds effective Spell Damage directly: 251 ordinary damage at
250 Spell Damage before other modifiers. The fresh hardened Linux zone build,
108 compiled production-method checks, 12 spell regressions and eight rollout
failure tests pass. Owner-authorized PR #127 is merged to main and deployed to OVH.
Post-deployment health checks passed and access is open. Gameplay QA remains
outstanding. [Scope and exact QA](releases/throw-stone-20261009.md).

## Historical passive AA tuning: 40% on October 9 (superseded)

The owner increased passive AA from 20% to 40% on October 9, alongside unchanged
full leveling XP. AA focus remains 0/100. The guarded rule update, 129 native-method
checks and eight operation tests pass; world and all twelve zones reloaded without
restarting. Existing AA progress and other rules remain. In-game reward/persistence
and combined build balance acceptance remain open.
[Tuning, evidence and exact QA](ops/passive-aa-forty-20261009/README.md).
[Original implementation](releases/passive-aa-20261004.md).

## Nightcap loading artwork published

PR 124 is merged into main (`70fd26a`). Signed game **2026100407** and desktop
**0.4.0** are live on OVH. All 55 numbered loading screens and the resource
fallback now use the ten approved Nightcap paintings. All 104 public game files
and the desktop executable verify over HTTPS; the previous 48 game files,
stable starter, player settings and running services are preserved.
Fully close EQ and the launcher, then reopen the normal Nightcap shortcut to
receive the desktop and game update. Native decoding and installation/recovery
tests pass; viewport appearance and progress-text placement remain player QA.
[Release evidence, rollback and exact visual checks](releases/loading-screens-20261004.md).

## Universal trading and one-platinum NO DROP resale deployed

The policy deployed from main `1a5c0fe` remains active in the current zone-hunt
OVH image, with full-catalog verification repeated after that rollout. All 309,409 hosted definitions have
effective tradable flags, including saved attunement; the 171,561 original NO
DROP definitions sell for 1pp per unit at merchants and through `#sellall`.
Full-catalog verification, all five binary hashes, 12 zone workers, backup and
player/content/client preservation checks pass. That deployment retained client
2026100406; its game files are also preserved in loading-gallery release 2026100407.
Ordinary prices remain; the 448 new zone-hunt definitions have zero resale. Merchant previews may differ from the fixed receipt.
Player trade/sale acceptance and repeatable-reward economy QA remain open.
[Deployment, rollback and exact QA](releases/free-trade-20261004/README.md).

## NPC animation follow-up published for pet retest

The owner confirmed that 2026100404 repaired beetle walking/death, while
Enchanter weapons still twitched under stationary nameplates. PR 123 preserves
the graphics engine's native IVM identity, a second requirement beyond the
animation-family repair. Proxy **0.7.7-dev**, first published in 2026100406,
remains unchanged in current release 2026100407, alongside all 48 prior files
and the existing helmet assets.
Close EQ and press Play in the normal launcher to update. Pet idle/follow/combat,
zoning/relog and broader NPC visual acceptance remain open.
[Native cause, deployment and exact retest](releases/npc-animation-20261004/enchanter.md).

## Winged Paladin helmet snug-fit update

Blender/Unity assets and all 24 original-race/gender fits are built. Item 990500
exists in the live database and shared-memory cache with Classic raid stats.
Owner QA exposed two native requirements: contiguous head meshes and the actor's
shared material palette. Both are repaired in source 292aef4 and signed client
release 2026100403, published under the owner's live-testing instruction.
All 25 tests pass; 46 other client files and service identities/start times are
preserved. Game/DB are healthy. Camil 999521 uses head material 90.
The owner's latest screenshot confirms native Classic rendering on Camil, but
the shell is too wide. The revised fit narrows High Elf male by 22.9% and all
24 fits by 5.7-25%. Blender/Unity previews, 27 regressions and actual crown-plane
clearance checks pass. Signed candidate 2026100405 is prepared; publication
verification is pending. Native fit, player wear and reference fidelity remain
open. [Snug-fit evidence and QA](releases/winged-helmet-snug-20261004/README.md).
[Material repair and retest](releases/winged-helmet-materials-20261004/README.md).
[Deployment evidence](releases/winged-helmet-20261004/README.md).
[Current evidence and exact QA](helmets/winged-paladin.md).

## Blessing lifetime repair deployed for owner retest

The October 3 reconnect repair was insufficient: RoF2 expired finite-formula
blessings on its next tick because native effects used duration -1. Main
`7a645ebf` and fresh paired world/zone now preserve policy duration -1000 in
native effects; icon countdowns are unchanged. Exact native regressions and
closed-gateway hash/data-preservation checks pass. Current helmet client release
2026100403, Camil, tunnel quests and player progress are retained. Wait at least
30 seconds after hailing, open inventory, then relog without another hail and
compare speed/stats. Actual player acceptance remains open.
[Evidence and exact QA](releases/blessing-lifetime-20261004/README.md).

## Compact tunnel service layout deployed for visual QA

The owner accepted the six-resident campfire arrangement. PR 119 is on main and
the server update is complete. The new layout
pairs trainers and merchants in four compact gatherings, tightens the tradeskill
workshop by about 48%, groups traders and reroutes walkers. All 119 actors and
their functions remain. Full backup restoration, guarded forward/rollback,
data preservation, installed quests and server/public-session checks passed.
No client update is needed; rendered crowding and station interaction QA remain
open. [Layout and exact owner QA](releases/tunnel-compact-20261002/README.md).

## Spell-selection menu cache correction deployed for owner QA

Signed release **2026100202**, proxy **0.7.4-dev**, introduced this repair,
retained in current **2026100203 / 0.7.5-dev**, after PR 116 merged to
main. It refreshes native menu labels and ordering after class snapshots, fixing
cached 255 levels while preserving canonical scroll inspection. All 70 patch
sites, native regressions, runtime/launcher/loot suites, 46 hosted files and
existing-updater installation pass. The other 44 assets and all five production
services are preserved. Close EverQuest and click Play to update; check that
Pet > Sum: Water shows **02 - Elementalkin: Water** before memorization and after
zoning. [Evidence and exact owner QA](releases/spell-menu-20261002.md).

## Advanced loot action repair deployed for owner QA

Signed client **2026100203 / 0.7.5-dev** and matching world/zone binaries are
live from main. Loot All collects eligible earned drops across the current zone,
reports its result and offers one bulk NO TRADE confirmation. Each row has
Ignore; Filters has Remove. Corpse rights, receipts, bag/lore/cursor checks and
classic/public range remain enforced. All 46 hosted files, native process hashes
and closed-gateway data preservation checks pass. This retains the spell-menu,
pet, model and tunnel/campfire repairs. Close EverQuest, click Play and use
`/advloot`; real inventory/filter acceptance is pending the owner's test.
[Diagnosis, evidence and exact QA](releases/advanced-loot/ACTION-REPAIR.md).

## Compact pet window repair deployed for owner QA

Signed production release **2026100104** corrects native buff-panel resize
anchors that covered the compact roster and commands. All 46 hosted files
verify; only the pet UI changed from 2026100103. Production services and other
assets are preserved. Close the game and click Play in the normal launcher to
apply it. Existing saved window sizes remain; resize down if needed. Rendered
acceptance remains open in the [repair report](releases/pet-window-layout-20261001.md).
## Adventure Journal / Epic0.5 — current Last Lantern release

The original eight-task foundation is superseded by the November7 installed
[Last Lantern campaign](adventure-journal/release-20261107/README.md). Use its
paired operator and [normal-player QA](adventure-journal/release-20261107/CAMPAIGN-QA.md),
including the level50 continuation and earned outfit; do not install the old
prototype migration independently. Deployment is verified; player acceptance is open.

## Character-selection crash repair deployed for owner QA

The [October 1 material repair](releases/character-select-crash-20261001/README.md)
fixes missing shared materials in seven imported classic models. The player's
crash dump identified a null material after login, before character selection.
Signed production release **2026100103**, proxy **0.7.2-dev**, introduced this
repair, retained in **2026100203** through the existing launcher: opening it and clicking **Play** applies the patch before
starting the game. No reinstall is needed. All 22 archives pass material,
geometry, animation and texture preservation checks; the independent review,
six focused regressions, full Go and native tests pass. All five production
services and the starter/desktop/guide are preserved. All 46 hosted files and
the signature verify; the existing updater installed 2026100103 into E:/Nightcap
with all INIs and original executables preserved. Actual character-screen
and world-entry acceptance remain open with exact steps in the incident report.

## Spell inspection correction deployed for owner QA

The [spell inspection audit and fix](releases/spell-inspection-20261001.md)
removes 18,990 unusable original-class entries across 7,636 scroll items. Both
native inspection paths and all canonical class levels pass automated checks.
Owner-approved PR 101 is on main. Signed production release **2026100102**,
proxy **0.7.1-dev**, introduced this fix on OVH with 67 patch sites. Current
release **2026100203** retains it with proxy **0.7.5-dev**.
The original spell-inspection release passed hosted checks for all 46 files,
signature verification and installation through the production controller. That
release changed only the DLL and patch catalog, preserving all five services and
other assets. Close the game and reopen the patcher to apply the current update.
Rendered owner acceptance remains open with exact merchant/inventory QA linked.

## High-impact Play incident repair deployed

The [October 1 startup repair](releases/launcher-play-20261001/README.md) fixes
PFS version-2 archives exceeding RoF2's 8 KiB block limit. Signed game release
**2026100101** introduced the repair, retained in current **2026100203**. That
repair replaced all 22 archives and their matching proxy, preserving all 14,858
extracted entries and the other 23 managed files. The material repair above
subsequently updated seven WLDs. Production services, desktop/starter
and guide are unchanged. Regression, native, Go and publisher checks pass;
all 46 hosted files and the existing production signature verify over HTTPS.
Visible Play and post-login model loading still require the exact linked QA;
computer-control access to Nightcap was denied after the isolated login-UI run.

## Social tunnel revision deployed for owner QA

[The revised gathering layout](releases/tunnel-social-20261001/README.md)
accounts for all 119 actors, names class merchants, restores the six missing
residents, groups crafting in one corner and places the Chronicler by Shady.
Geometry, guarded database recovery and silent resident behavior checks pass.
[Activated October 2](releases/tunnel-social-20261001/PRODUCTION.md) after a full
backup restore, 17 SQL checks, 59 preservation checks, 72 installed quest
assertions and four public handshakes. The native image is preserved. This
supersedes the September 30 placement; rendered owner acceptance remains open.

## Tunnel class courts baseline

[Eight class courts and Khaleid](releases/tunnel-class-courts/PRODUCTION.md) are
the September 30 baseline, with placements superseded by the social revision
above. Matching class/profession
uniforms, Roman supply pages, Khalure's Druid Rings subtitle and Khaleid's Classic
wizard travel are installed. Fresh backup restore, 19 SQL checks, 50 preservation
fingerprints, 26 installed-file quest assertions, 15 native hashes and four
public handshakes pass. Exact visual/interaction QA remains open.

## Advanced loot deployed for owner live QA

The [advanced-loot release](releases/advanced-loot/PRODUCTION.md) has a native
RoF2 window and server queue, saved filters, personal/shared controls, checked
item/coin transfers and saved-state receipt protection. Focused fixtures and
the disposable SQL rehearsal pass. The clean world/zone build and locally signed
QA package pass compilation, installation and actual RoF2 startup. Isolated
login/world/ecommons services boot successfully. Per the owner's explicit request,
PR 91 merged to main and the paired hardened production build is live on OVH.
Signed game release **2026093006** introduced this client content; the current
**2026100201** release retains the server contract and includes the client
interaction repair above through the usual starter.
Backup restore/migration rehearsal, 47 preservation checks, all 15 native process
hashes, application-account permissions, all 46 hosted client files/signature
and four public native handshakes passed. [Owner live QA](releases/advanced-loot/LIVE-QA.md)
remains open. The isolated port cutover was superseded and not performed.

## Classic models deployed

The [classic-model release](releases/classic-models-20260930/PRODUCTION.md)
adds a mandatory client policy, 22 isolated classic archives, original elemental
palettes and 98 remake mappings. Existing INI settings cannot silently opt in.
Signed game release **2026093004** introduced this policy, retained in the current
**2026100201** release through the existing patcher after
the owner's explicit main/server instruction. Native x86, archive integrity
and packaging checks pass. Rendering and owner acceptance remain open. Creatures with no old
counterpart retain their existing model, as the owner explicitly requested on
September 30. The policy choice is resolved; see the [coverage audit](releases/classic-models-20260930/scope-audit.md)
for the mapping scope and remaining visual acceptance.

## Enchanter animation commands deployed

Enchanter animations now accept standard pet commands without an AA unlock on
the live OVH server, including when Enchanter is a secondary class. The fresh
zone build, native command checks, backup restore, preservation and live process
checks passed. No client update is required. [Deployment and recovery evidence](releases/enchanter-animation-pet-commands-20260930/PRODUCTION.md);
[owner in-game QA](releases/enchanter-animation-pet-commands-20260930/QA.md) remains open.

## Combat and item repair candidate

[Monk fists and tier spell/heal fixes](releases/combat-item-fixes-20260922/README.md)
are under verification, not deployed. The personal casting bar also freezes
outside combat while spells finish; its cause remains open. Ten focused tests
and full-table item migration/rollback rehearsal pass. Full native build and
nine balance-audit tests also pass.
[Gameplay acceptance](releases/combat-item-fixes-20260922/QA.md) remains required.

## Three-pet management deployed for live QA

The [pet management release](releases/pet-management-20260922/README.md) shows
all three pets with shared commands by default and individual selection by name
or world target. Owner-approved main/OVH activation completed September 27.
Game 2026092201 and automatic launcher 0.3.1 are published; E:/Nightcap is updated
and its actual startup passed. All 15 native hashes, 46 preservation checks,
a full backup restore, 47 publication/rollout fault cases and four encrypted
handshakes passed. The updater now locks only its exact client executable, so
independent Legends installations do not block it. [Production evidence and
recovery](releases/pet-management-20260922/PRODUCTION.md).
[Owner graphical/gameplay QA](releases/pet-management-20260922/QA.md) remains open.

## Tunnel services and starters deployed

The [travel alcove](releases/tunnel-travel-alcove/README.md) replaces the ten city
stones with Merrin and three rustic props. The owner explicitly authorized main
promotion and production deployment on September 22. It is live at
`play.nightcapgame.org`: exact content, three quest hashes/syntax checks,
46 preservation fingerprints, all 15 native process hashes and four encrypted
public handshakes passed. [Production evidence and rollback](releases/tunnel-travel-alcove/PRODUCTION.md).
The owner's silent-hail report exposed a deployment path error: production loads
`plugins/`, but the helpers were under `quests/plugins/`. The
[September 22 hail fix](releases/tunnel-travel-alcove/HAIL-FIX.md) is live after a
graceful restart; the configured runtime passes all 25 quest checks, preservation
and native hashes match, and no new quest errors were found. On September 30 the
owner confirmed Merrin is fixed. His three production files already match main;
the installed handler, scoped content and current pet-release native hashes
were reverified without a restart. [Owner report and current verification](releases/tunnel-travel-alcove/OWNER-QA.json).
All ten destinations and return/PoK books remain; the complete round-trip,
appearance and pet QA matrix remains open. The September 22 recovery wrapper is
pinned to the old native image: read the current-target caveat in the hail-fix
guide before recovery. The earlier local QA deployment remains dated evidence.

[Deployed scope, evidence and exact QA](releases/tunnel-services-starters/README.md):
22 supply merchants, six crafting stations, all 16 trainers, eight walkers,
varied first-name OOC/auction and two finite offers per tunnel trader. Creation
provides 100pp, a primary-class weapon and a 10 AC/+5 main-stat robe. Includes the
latest inventory refresh repair. The owner explicitly authorized main promotion
and OVH deployment on September 21. The server is online: all 15 running native
hashes, 19 runtime files, exact static content, 46 preservation checks and four
encrypted native handshakes passed. A full production-backup restore, forward /
rollback rehearsal and 34 content regressions passed before application.
**Deployed for live QA; manual gameplay acceptance remains open.**
[Activation and rollback evidence](releases/tunnel-services-starters/ACTIVATION.md).

For the reported spell level/filter issue, the owner's `E:/Nightcap` installation
was stale at game release 2026092003 / proxy 0.4.2-dev. The signed production
updater installed 2026092006 / proxy 0.5.0 and verified all 22 managed files. The
desktop Nightcap shortcut now opens `E:/Nightcap/nightcap-launcher.exe`; close the
old nested launcher before reopening it. Real spell levels and merchant filtering
still need the [in-game check](releases/tunnel-services-starters/QA.md#spell-display-and-filter-follow-up).

## Inventory class refresh deployed

[The class-selection refresh fix](releases/inventory-class-refresh-20260921.md)
is live on OVH. Selecting an extra class now publishes the class/AA snapshot
immediately, including when no new skills unlock. Seven regression controls,
the full native build, twelve rollout/rollback rehearsals, all 15 running process
hashes and four encrypted native handshakes pass. Eight player/merchant
fingerprints and all rules were preserved. No client update is required; manual
visual acceptance remains in the linked QA steps.

## Permanent patcher deployed

[Launcher 0.3.0](releases/permanent-patcher-20260920.md) established the stable
starter, automatic launcher updates and patch-before-Play on September 20.
Players keep their game folder and use the same shortcut. That historical release
verified launcher 2026092001 and game 2026092006, with 22 managed game files;
it did not restart production. Its native/Go/UI checks and 63 publication failure
rehearsals passed. The current launcher is 0.3.1 / release 2026092701 and the game
is **2026100201** with 46 files, as recorded in the incident repairs above. Owner in-game
acceptance remains open. [Release operations](ops/permanent-patcher.md).

## Production NPC and spell-access repair deployed

[Release 2026092005](releases/production-bugfixes-20260920.md) is deployed on OVH
with launcher 0.2.2 and 22 signed client files. It repairs secondary-class vendor
usability, level-255 scroll handling and the missing resident OOC API. The owner
explicitly requested main promotion and then production application.

All 15 running native process hashes, 33 runtime files, 30 resident afterimages,
hosted signature/file hashes and four encrypted native handshakes passed for that
release. Eight player/merchant preservation fingerprints and all rules stayed
unchanged. At that release, market epoch 3 had ten finds, six sales and four buys,
each quantity one; the tunnel deployment above supersedes that market stock. A validated
full backup and the previous image/plugin are retained. Players must install the
new launcher/client update; [exact in-game QA](releases/production-bugfixes-20260920.md#exact-owner-in-game-qa)
remains open. The original workspace client and local QA server were not changed.

## Production launcher and hosting candidate

The earlier [coordinated hosted update](releases/hosted-main-update-20260920.md)
was deployed for owner QA and is superseded by the repair above: launcher 0.2.1, signed release2026092004, 22 client files and matching
economy-aware native binaries. All 15 running native process hashes, hosted file
hashes/signature and four encrypted native transport checks pass. Eight player and
merchant fingerprints are preserved; no schema/content migration was replayed.
Market stock rotated once to epoch2. Lavastorm travel readiness stays closed.

A separate [production hosting/launcher candidate](../deploy/production/README.md)
implements hosted signed updates and launcher-managed encrypted transport for ten
friends. Infrastructure, private-account provisioning, backups and guides exist.
The owner selected OVH + Cloudflare; follow the [short setup guide](../deploy/production/QUICKSTART.md).
The owner-test deployment is running at `play.nightcapgame.org`: database restored,
private world registered, Cloudflare IP blocking verified, and signed production
release2026092005 published. Native transport handshakes pass through the encrypted
relay; actual RoF2 login/gameplay and R2 backups remain open. See
[OVH activation and recovery evidence](releases/ovh-activation-20260920.md).
GitHub Actions deployment remains unimplemented. Automatic patch-before-Play and
launcher self-update are implemented by the permanent patcher above. The running local QA server and workspace clients are unchanged.

## Local living economy QA candidate

Finite city-merchant finds, ten EC traders and all six requested residents are
**active for QA** after owner-approved backup/restart. The corrected world and
all eight zones have verified running hashes and clean checked startup logs.
Epoch 1 has 10 finds, six WTS and four WTB offers, each quantity one. Existing
player/merchant fingerprints are unchanged. Dated P1999 prices are scaled for
observed earning boosts before premiums. [Activation evidence](economy/ACTIVATION.md).

Initial activation exposed stale build artifacts; the corrected paired rebuild
and regression guard are recorded in [verification](economy/VERIFICATION.md).
The Classic Lavastorm server map alias is repaired. The owner has now supplied
matching client terrain: archive inspection and five ring samples pass, and the
two pinned assets are staged. The signed QA update is not installed; dependency
approval was blocked by the approval service's usage limit. Khalure still offers
the other eight Classic rings and rejects stale Lavastorm links. Neither client
was changed by this repair. [Client prerequisite](economy/residents/CLIENT-TERRAIN.md).

Costume rendering, normal-account transactions, pricing balance and owner
[in-game QA](economy/QA.md) remain open. [Resident QA](economy/residents/README.md)
includes all six appearances, Trift's OOC story and offered ring landings.
Source promoted to **main** at the owner's explicit request; this is not manual
acceptance or a new deployment. [Promotion scope](releases/main-promotion-20260920.md).


## East Commonlands hub QA candidate

The approved tunnel hub is active on the development server and its source is
promoted to **main**. It moves22existingservices, adds ten paired Classic travel routes
and a PoK bridge, sets new starts, and repairs Ancient Attunement in place.
Existing player state, binds, merchant stock and original travel doors are preserved.
World and all eight zones have verified hashes and clean checked startup logs.
Signed client release **2026092002** is required. Its20files and actual startup
passed on the separate QA client copy. Close the old launcher and use the new
release executable listed in [activation evidence](releases/ecommons-hub-20260920/ACTIVATION.md).
The usual launcher executable is awaiting replacement because Windows has it open.
Owner [in-game QA](releases/ecommons-hub-20260920/README.md) remains open after the
explicitly authorized source promotion.

## Three-pet QA candidate

The server candidate supports one permanent summoned pet per held class, shared
ordinary pet controls and separate eight-slot armor loadouts. The 36 native
class/summon permutations, attack/range cases, migration cases and transactional
failure checks pass. [Evidence and exact owner QA](releases/multiclass-pets-20260919/README.md).
The QA candidate is active: world and all eight zones have verified hashes,
with a fresh backup and clean checked startup logs. [Activation evidence](releases/multiclass-pets-20260919/ACTIVATION.md).
Source is promoted to main; manual acceptance remains pending. The pet feature itself needs
no new client hook; the current EC hub requires release2026092002 above.

The [East Commonlands tunnel proposal](pok/ecommons-tunnel-proposal.md) was approved
and implemented in the September20QA candidate above. Historical proposal findings
remain dated evidence.

## September 19 gameplay release

Signed release 2026091906 installs the client-only silent UI repair: login and
pet armor requests bypass local slash-command echo/history. The usual launcher
now contains 1906. Original-client installation, all 13 file hashes, and actual
startup with proxy 0.4.2 / all 12 features pass; in-game silence QA remains open.
[Delivery and exact QA](releases/client-silent-ui-20260919.md).

The seven requested client/server changes are implemented. The matching world
and all eight zones are now running the verified September 19 build; pet armor
schema and the compact exotic PoK hub are applied. The full backup, fresh guarded
migration/rollback rehearsal, running binary hashes, retained rules and merchant
stock are recorded in [live activation evidence](releases/client-gameplay-live-20260919.md).
The owner explicitly authorized live activation and main promotion before manual
acceptance. [Exact in-game QA and limitations](releases/client-gameplay-20260919.md)
remain open.

Signed client 2026091905 repairs an actual skin-load failure found in owner QA:
the generator's namespace rewrite made RoF2 reject Nightcap and fall back to
Default. The repaired package retains automatic skin selection, preserves the
native schema header, and rejects the old invalid assets during packaging.
[Repair evidence and current delivery](releases/client-skin-repair-20260919.md).
Release 1905 established the repaired skin baseline; 1906 supersedes that launcher.
Installation and startup passed on both the separate QA copy and, after the
owner's explicit folder override, the normal original client. All 13 signed files
and all 12 runtime features were verified. The launcher is ready for owner login;
native character UI loading and gameplay acceptance remain unverified.
Unknown AA title strings remain an open catalog issue (#16); no abilities or owned
ranks were removed to hide them.

## Local QA launcher

The owner confirmed the delivered QA launcher works on September 15, 2026.

A signed offline QA package installs/repairs the 13-file client inventory and
launches the separate supported RoF2 copy with verified runtime health. Use
[the QA executable path and instructions](releases/launcher-qa-20260915.md).
The normal development preview remains unconfigured. Hosted production updates,
Windows signing and full in-game client acceptance remain open.

## Test branch consolidation

After the owner merged PR #52 into dev, all committed source work was consolidated
through dev into test; the owner then requested promotion of that consolidated
source to main (2d18e10). The client implementation is unchanged from the reviewed
phase-20 build; historical branch reconciliation introduced no code changes.
[Exact promotion scope and native/in-game QA](releases/test-consolidation-20260915.md).
This source promotion does not deploy a client or enable the default preview.

## Deployed for live QA

| System | Current state | Remaining acceptance |
|---|---|---|
| PoK hub | Compact 22-service exotic hub; 16 class merchants, 1,747 listings / 1,229 unique items | Grounding, paths, Find, shop and quest interactions |
| Class guidance | Primary/Second/Third on login, hail and commands; both extra slots selectable from level 1 | Normal-account selection, confirmation, release and persistence |
| Bags | 22 positive prices, base 10â€“7,500 platinum; flags/stock retained | Quotes, wallets, restrictions, resale refusal and economy |
| Earned AAs | Purchases/grants/refunds and atomic native class release; paired binary/plugin | In-game counters/effects, reconnect, failure recovery and rendering |
| Five server fixes | Held-class weapon damage, extra-pet ownership/orders, direct-AA duration and owned-AA profile handling | Exact per-build gameplay matrix |
| Skills | Canonical 58,359-row caps; value-1 unlock policy, existing held-Monk slice | Full class/slot coverage and client Skills/trainers |
| AA XP | Minimum level 1 survives matching world startup | Actual XP award/allocation and persistence |
| Waypoints | Marker discovery quest and relocated PoK travel service | Discovery, recall, safe arrivals and Explorer completion |

[Exact live QA checklist](releases/live-qa-20260915/QA.md) ·
[Deployment and rollback](releases/live-qa-20260915/README.md).
The server release entered dev/test in PR #49. The owner subsequently authorized
all gameplay to move to main for live testing; [promotion record](releases/main-live-qa-20260915.md).
Manual gameplay acceptance remains pending. The September 15 deployment did not
include the new client patch or permanence policy; the September 19 release above
supersedes those portions of the live baseline.

## Issue disposition

**14 open issues** at the latest September 15 query. Six completed issues closed after evidence publication:
#8, #9, #12, #21, #24 and #25. Three reports were administratively consolidated:
#38 â†’ #13 (equipment), #39 â†’ #36 (trainers), #20 â†’ #19 (song landing).
Their unresolved acceptance was preserved; consolidation did not fix the bugs.

| Open issue | What remains |
|---|---|
| #4 | Native AA Class column implemented in September 19 release; in-game acceptance pending |
| #10 | Full multiclass/client/launcher release contract and owner acceptance |
| #11 | Original best-of-stat/AC/stat-cap and heroic-regeneration acceptance |
| #13 | Caster/equipment parity, including off-base client equip submission |
| #14 | Branded launcher, asset manifest and clean-install experience |
| #15 | Hardening, self-update and release pipeline |
| #16 | Missing client titles; preserve owned/system AAs while selecting a remedy |
| #17 | Hub vendor routing awaits QA; global tooltip widening/per-character solution remains |
| #19 | Both movement speed and song landing while running remain unverified/unfixed |
| #22 | Deployed bag prices need economy and in-game purchase acceptance |
| #23 | HTML complete; GitHub plan rejects Pages for the private repo (422); hosting choice required |
| #26 | Approved augment design; no deployed content |
| #32 | Restored waypoint baseline is on main for live QA; full discovery/Explorer acceptance remains |
| #37 | Level-1 AA XP rule now durable; in-game XP proof pending |

#36 is now closed in GitHub, but its body retains unchecked Skills/dual-wield/
trainer acceptance. Those requirements remain part of #10; tracker closure is
not additional gameplay evidence.

Numbers are a dated snapshot. [Live issue tracker](https://github.com/frank-grimes-jr/nightcap/issues).

## Website and documentation

The owner explicitly approved updating and publicly publishing the HTML through
GitHub Pages. The standalone site uses Home, Features, Major Changes and FAQ tabs.
It identifies the release as live testing and contains player-facing information.
Publication verification is recorded in [the website runbook](ops/player-website.md).
The static payload is committed on `gh-pages`, but GitHub rejected activation
with HTTP 422 because this plan does not support Pages for the private repository.
The public URL is not live. A hosting choice remains, independent of the
owner-authorized gameplay promotion.

## Operational lessons

World deletes rule names absent from its compiled catalog. Build/deploy matching
world and zone when rules change; verify `Character:AAExpMinLevel=1` after boot.
PoK cached NPC state overrides fresh spawn placement. The release rehearsed and
removed exactly 17 stale custom states, preserving 245 others. Current backups
and binary/file manifests are retained under `artifacts/live-qa-20260915/` locally.

## Client delivery development (not deployed)

Merged PR #52, now included in test, contains signed manifest verification, full asset staging, guarded
Windows installation/recovery, a Wails/Vue launcher preview and native controller,
a shared configuration/patch-site preflight gate, and a scoped
equipment-submission DLL candidate. The proxy now consumes configuration and
emits process-bound health through synchronous first-export initialization.
The launcher validates that protocol. A new native entrypoint bootstrap passes
disposable-process tests, including actual candidate rejection before main.
Go session orchestration now joins the signed launch lease to native health
approval. Wails now dispatches that backend with serialized Play/Stop state. Production
release policy and supported-game startup acceptance remain required before
enabling the default preview.
Automated fixture tests and independent reviews pass; no new client binary has
been deployed. Native launcher QA, release signing/hardening, remaining client gates
and in-game acceptance stay open. Current [development plan](ops/client-delivery-plan.md)
and [bootstrap evidence](milestones/phase-15-report.md) preserve these gates.

### Verified launch preparation candidate

The launcher now prepares a cached signed release through retained Windows read
locks, including exact executable/config/catalog preflight and validated PE
entry/initializer metadata. The locks allow execution while excluding updates
and path replacement. The native x86 helper now passes private-pipe approval and
owned-session failure tests. Go now requires signed helper inventory, validates
actual process-bound health and retains lease/job ownership through session exit.
Wails Play/Stop wiring and cached offline discovery now pass controller/browser
tests. Production release policy and native supported-game acceptance remain
pending; default Play remains disabled.
[Current evidence](milestones/phase-20-report.md).
