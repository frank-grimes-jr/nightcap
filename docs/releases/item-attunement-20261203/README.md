# Item Attunement AA · live for testing

The owner subsequently reported a missing RoF2 list entry. The [December 4 visibility correction](../item-attunement-visible-20261204/README.md) supersedes the initial rank/type allocation; the original operational receipt did not establish visible-client acceptance.

Deployed after the completed AC/STR release on main `1e39f8598`. All twelve production workers map zone `cc1dfc09` and stayed stable across fifteen seconds; native, quest and database errors are zero. A fresh stopped backup, saved-state/market, rules, quests, caches, other binaries and unrelated services passed preservation checks. Signed game `2026120301` is published with all 150 HTTPS files verified, including 149 retained assets. Fully exit EQ and use normal launcher Play. Owner in-game and balance acceptance remain open; the public wiki is unchanged.

Implementation began from `ad375c13e`; the release exactly reproduced both AC/STR
predecessors before adding Item Attunement. LocalDev remains on the AC-only
image; its separately linked AA candidate is staged and has not been installed.

Item Attunement is a free single-rank General AA. Make its hotkey after unlocking
it. Each use permanently converts one unspent AA point into normal XP for the item
training in Power Source slot 21. The owner selected the experience needed to earn
one focused AA point at the character’s current level: round up the actual native
level span divided by the clamped positive `AA:LevelBasedPointsPerLevel` rule.
The million-unit AA storage scale and the player’s current allocation are not
conversion multipliers. See [the decision](../../adr/0079-item-attunement-aa.md).

The ordinary 80/160/240-equivalent training curve, item family eligibility,
recommended/required levels, metadata, augments, dye, saved GUID and lore checks
remain. Intermediate quality progress carries; final-quality overflow is lost.
An empty, ineligible, malformed or already-final item costs nothing. Zero points,
invalid AA state, disabled training, dead/unconscious/casting state and an invalid
level-based progression rule refuse activation. Combat XP training still works
without spending points. Converted points are permanent spending, not refundable
rank ownership. There is no actual reuse timer.

## Source and automated verification

- `common/item_xp_aa.h`: native family 30202, rank/string 50001, collision checks
  (including dangling `next_id`) and XP inversion. Classes 1–17 and all 17 deities.
- `config/aa-policy.json`, `tools/aa_tbs_policy.py`, generated
  `common/nightcap_aa_policy.h`: exact single-rank access; existing ranks preserved.
- `zone/aa.cpp`: catalog insertion, earned ownership checks, wire hotkey metadata,
  native activation dispatch and immediate ready packet. Spell 8 is never cast.
- `zone/advanced_loot_inventory.cpp`, `common/item_xp_inventory.h`: one atomic
  item/wallet/accounting UPDATE, no retry; existing quarantine suppresses stale
  disconnect/inventory saves. The original two-argument combat ABI is preserved.
- `tools/item_xp_aa_client.py`: adds only four matching dbstr keys and rejects
  collisions; does not edit reference clients, sign or publish anything.
- `tools/tests/test_item_xp_aa.py`, `test_item_xp_native.py` and fixture:
  conversion/rule boundaries, catalog collisions, client text, actual native
  award/metadata path, success/repeat use, no-charge rejections,
  engine/trigger/session refusals, lost acknowledgment and publication failures.
- `test_aa_cooldown_identity.py`: actual earned activation, hotkey catalog and
  repeat use, plus the existing family isolation and timer regressions.
- `test_item_xp_aa_database.py`: native-generated SQL executed on synthetic
  temporary tables in a disposable, network-disabled MariaDB 10.11 container.
  Success, replay, inventory/accounting drift, both directions of pending session
  wallet changes, XP checkpoint, transaction rollback and a late
  CHECK failure preserve atomicity. No player rows or runtime are changed.
- [build.json](build.json): both changed full translation units compile in a
  fresh QA stage using retained December 2 source mappings. This is not a linked
  release binary or installation. Source fingerprints are normalized LF inputs.

Focused commands, from this checkout:

```powershell
$env:PYTHONPATH = "$PWD/tools"
python -B -m unittest discover -s tools/tests -p 'test_item_xp_*.py' -v
python -B -m unittest discover -s tools/tests -p test_aa_cooldown_identity.py -v
python -B -m unittest discover -s tools/tests -p test_aa_tbs_policy.py -v
python -B tools/aa_tbs_policy.py --check
# Optional, isolated database container; no game data or network:
$env:NIGHTCAP_ITEM_XP_AA_DB_TEST = '1'
python -B -m unittest discover -s tools/tests -p test_item_xp_aa_database.py -v
```

## Pairing and rollout boundary

No SQL/content/rule migration, item cache, spell cache, quest or client DLL change.
The connected session owns pending normal/AA XP and its wallet, as in existing AA
purchases. The joined statement checkpoints these with item training and rejects
spent/expended accounting drift. Wallet-only administrative edits must happen
offline; competing active sessions are unsupported. No unrelated profile save
runs before the transaction, table and trigger guards.
Build/link a new zone from the current retained runtime source, preserving unrelated
newer overlays, and pair it with the four signed dbstr keys from the **current**
authenticated client channel. The existing client training-display fix is required
for same-zone visual progress. No protected `Client_RoF2_Dev` files were edited.
AA reload alone cannot install this C++ change. Fully exit EQ and use normal
launcher Play for paired client text. Use the supported LocalDev/OVH full-runtime
release procedure only after separate authorization, with current stopped backup,
saved-state/market preservation and worker verification. No deployment is implied.

After a player owns the synthetic rank, rollback must retain its catalog definition
and ownership resolution. Disable `Items:PowerSourceItemXP` to stop new training
while retaining compatible binaries/metadata and all earned item/point state.
Do not roll back to an image that cannot resolve rank 50001; it can invalidate AA
saves. Never restore inventory/player snapshots or refund converted points during
rollback. A public signed-text counter requires a higher corrective release.

## Exact player QA before promotion

1. On the paired client, use a level-50 ordinary character in East Commonlands.
   Open General and unlock Item Attunement for zero points, including with an empty
   wallet. Make Hotkey must be enabled. Repeat on a Cairnwright and a Veeshan Bard.
2. Give the character earned unspent points through the approved QA setup. Put an
   eligible Normal item in Power Source; record wallet and `#itemxp`. Click once:
   wallet decreases by exactly one and item progress increases by the documented
   current-level XP conversion. Normal XP and partial AA XP remain unchanged.
3. Click again without waiting. Each click spends exactly one and refreshes the
   AA wallet; ordinary AA cooldowns remain intact. Compare allocation 0/50/100:
   the conversion at the same level is unchanged. Compare levels 1/30/50 with
   valid level-appropriate items and actual `GetEXPForLevel` thresholds.
4. Train through Normal→Polished→Exalted→Ascended and the corresponding Hunt path.
   Verify tier ID/name and intermediate carry; final overflow is discarded.
   Check saved augments, charges, binding, explicit dye, ornaments and grip.
5. Empty the slot, use a normal Power Source, a final-quality item, a disallowed
   item and an item below its level requirement. Each refuses without spending.
   Zero-wallet use also refuses. A lore-conflicting successor must cost nothing.
6. Check whole-percent display against `#itemxp` without zoning; a loose second
   copy keeps its ordinary name/stats. Zoning, camp/relog and a server restart
   retain the exact new wallet, spent accounting, tier and partial progress.
7. Release a secondary class and use an approved AA refund. Converted points must
   remain permanently spent; free Item Attunement can be unlocked again. Do not
   treat refunding purchased combat ranks as refunding training expenditures.
8. In a representative three-class build with legal AAs, buffs, pets and progression
   gear, confirm training gear still grants no worn bonuses and combat difficulty
   remains demanding. Automated conversion checks do not certify encounter balance.

Native RoF2/Hailstone behavior, combined-build pacing/balance and manual acceptance
remain OPEN. The wiki impact and publication boundary are in [wiki-review.md](wiki-review.md).

## Verified deployment evidence

[Production receipt](ops/production-verified.json), [public client verification](client/hosted-verification.json), [branch promotion](ops/promotion.json), [paired rollout and recovery](ops/README.md) and [linked builds](linked-builds.json) record the completed source/server/client delivery. Native player QA below remains open.
