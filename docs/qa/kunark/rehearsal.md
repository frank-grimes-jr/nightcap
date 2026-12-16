# Kunark integration rehearsal ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· December 16, 2026

**Hold global activation.** Main 708980675 was merged with private QA
5f9956b66 at 661e95149. The signed Twin Grip client and production
progression and dungeon documentation were retained. No gameplay
promotion or public wiki publication occurred. The working candidate
adds the epic fix below. The isolated native build used the retained
December 5 source base, the merged overlay and the retained dungeon
catalog. It is a QA build.

## 1. Integration

`python -B tools/kunark_catalog.py` emits only the verified dungeon
header. Compare its bytes with the assembled tree. The tracked
catalog alone omits HateSpawnSourceSQL and expects 176 rows for 186.
The retained mapping and SHA-256
1047e8bbd1435b89937a2b01117b177687287cc524eee31293b84608d40bb042
match the compiler input and 223 private spawns in both the isolated
copy and the read-only production count. No spawn or boss edits.
The native build requires world, zone and shared_memory. Preserve
the existing signed client. No client update for the exchange fix.

## 2. Destination policy

`python -B tools/kunark_destination.py` verifies config/kunark-destination.json.
It binds task 9840 and cap 60 to the class roster, native permissions,
1,308 Classic-compatible spell IDs and 2,112 existing AA ranks.
727 class assignments reviewed, 361 allowed across 16 classes. No
new AA ranks or authorization for a subsequent era. A higher-level
assignment still requires the correct held class. No change to the
Classic manifest or its release gate. The destination is a candidate
inventory. A reviewed activation change to personal_era_policy.py and
its manifest is still needed before changing era.json. A flag flip
alone is rejected. Never update expansion rules by hand.

## 3. Paired private staging

Cloned the stopped private realm and database onto separate volumes,
internal networking and a loopback-only client relay. Verified all 31
selected quest/plugin files and 14 generated earned reward scripts.
The copy already contained original VP, progressive and earned gear,
pacing, epic tasks and all 304 continuity rows. Verified all 304.
Used a character-free scratch schema for the guarded ladder generator,
then checked all 324 item identities and old stats before transferring
323 changes to the copy. Four Donal's Vambraces changed from type 11
to 10. A duplicate forward transfer changed zero. Inverse and reapply
matched all 11 table checksums for the expected state.

The following SHA-256 values identify the private inputs.

| Component | SHA-256 |
|---|---|
| World | 137b871ea39c58d22ab6ead05b0fc700e6235116df8867de39ba41ec47590cf8 |
| Zone after exchange fix | b6e4e07455f9533ea1c17ba36d38cd8673d7df978a58cb44294fec426c5559a4 |
| Shared memory | c3db49125ba81d22dda07f8ca68e417b07000f9e5d9bbe5ef6d703ff7cf262bc |
| Items | 43aefdd01209fd1907ae59dbe7c248241dc5816e8286195ac68d13f5133bfeff |

The item digest matches the six-dragon study. No new damage or
difficulty change. Existing combat evidence is in [summit.md](summit.md).

## 4. Connected non-GM tests

Two builds accepted the level-50 Chronicler quest in East Commonlands.
Reconnected after staging the four kill objectives. The return hail
completed the journal and persisted the credential. VP door 56 produced
the seal message with all five guardians alive and both doors stayed
closed. Staging the five 12-hour respawn timers and invalidating only
their non-corpse private spawn state let the same click open 56 and 57.
Door 135 in Skyfire admitted a level-60 credential holder without
a key. The level-54 holder remained in Skyfire. The server logged the 55 minimum.
An uncredited level-60 login in Skyfire was evacuated to East
Commonlands before it could click the door. Its scripted click
therefore failed as expected. Persisted zones were 108, 91 and 22.
Three private workers were exhausted on the first attempt. The
access tests were repeated after a clean restart with six workers.
The kill objectives and guardian deaths were simulated. This does
not certify an uninterrupted clear.

All 16 epic trackers were accepted on six profiles with staged class
ownership and eligible credentials. All 17 legacy items across 15
classes exchanged successfully. Exchanges deliberately do not finish
the quest. The Magician used Kihun Solstin to spawn the Master of
Elements, handed in all four staged elements in Plane of Sky and
received 828034 with journal 9863 complete. Other class turn-ins were
covered by handler tests. Full quests from acquisition through turn-in
and owner client acceptance remain open.

The exchange initially quarantined an undyed original. The item loader
interprets saved zero as the definition color. A matched control with
the explicit definition color succeeded while another zero failed.
The rebuilt zone allows either representation only for an earned
Kunark exchange where the current color equals both definitions.
Classic, dyed colors, GUID, charges, metadata, binding and socket
guards remain strict. Tests cover different destination defaults,
Classic, dyed items, failures, duplicates and retry. Rebuild zone and
restart the matched stack. No SQL or client update for this fix.

Final test runs passed 19 Kunark, 20 personal-era, two multiclass
spell, three Paladin progression and six grip checks. A bounded
Windows cleanup retry addresses sharing violations on compiler
working directories. The private audit passed 100 tests and eight
standalone checks. Interpreter checks passed 117 Perl epic, 30 Lua
final hand-ins, 90 earned, Rile partial and complete, 32 VP entry,
four Charasis and 121 seal assertions. Suites overlap.

## 5. Production and rollback

Read-only production observations on December 16 found expansion 0,
both level caps 50, enabled task 9840, five activities, one Chronicler,
no active or completed credentials, and no conflicts in the sampled
gear and epic allocations. Recheck immediately before any release.
`python -B docs/qa/kunark/preflight.py` emits aggregate read-only checks.
One of eleven checks blocked. Public VP already has saved condition
values 1=0 and 2=1 even though there were no saved VP spawns, events,
characters, corpses or timers. Switching only the defaults can therefore
leave the wrong version active. vp_conditions.py exercises the paired
change and inverse on temporary tables, including rejection of duplicates,
unrelated instances and drift. It makes no production changes.

A production migration must preserve other instances, back up both
tables, verify both defaults and saved public values, then switch both
to 1=1 and 2=0 in the same transaction. Restore both on rollback.
Do not run private-only migrations on a shared target. A fresh
production-shaped migration and rollback from Classic remain distinct
from reverting this already seeded QA clone. Post-play rollback also
needs earned items, timers, quests and character XP reconciliation.

The production checks also matched the five executable hashes of
the starting image used on the disposable copy. That image differs
from the retained private realm container. The cold start and item
rollback test covers the starting image on the QA data set only.
The rollback health check passed with all five original image
binaries. Each of the 11 table checksums matched after restart.
The image cache builder produced 233734f42b7d on those definitions.
Rebuilding with the retained private realm's matching cache builder
reproduced the original 3f70dfaf9af1 digest exactly. Do not mix
cache generators or copy the QA cache to another target.
Read-only game cache hashes match the signed production deployment.
LocalDev differed from its older socket release and matched the later
December 13 AA parity overrides for both items and spells. Preserve
the target-specific cache pairing. Wiki drift predates this work. Keep the public ledger unchanged.

Run `python -B docs/qa/kunark/rehearsal.py` for the reviewed source
fingerprints. Raw client traces, verification files and restore receipts
remain private in round24. No player wiki changes while unreleased.
Independent offline review verified the source pins, client outcomes,
reward rows, suite reports and inverse checksums. The post-boot check
and temporary volume removal are controller receipts.

## Required before a production decision

[Fresh content and rollback](clean.md) subsequently passed with the
LocalDev Classic tables and modeled VP overrides. Still verify the
target-specific installer and post-play recovery. Use the
existing earned-access rule. Verify an earned quest and a continuous
VP clear on a matched client, then obtain acceptance for promotion.
The current personal policy deliberately rejects era 1.
