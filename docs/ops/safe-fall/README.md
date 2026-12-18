# Safe Fall from a second or third class

December 17, 2026. DEV and test b8b2b6a60 passed. Main a0ddbde43 shipped
as signed game 2026121702. [Public verification](published.json) covers
the signed channel, 150 HTTPS file checks, launcher controls and five
unchanged services. Fully exit EQ and press Play. Connected player QA is open.

## Why both symptoms occurred

The RoF2 landing code calls GetSkill(39) at RVA 0x5AD3A. For a level 51
Paladin/Warrior/Monk with raw skill 5 the stock result was zero. This
skipped both the raw skill deduction and OP_SafeFallSuccess (0x2219).
A character without a trained, currently available skill should still skip them.

In eq-client-dll/src/trainer_hooks.h, SafeFallSkillHook preserves positive
native results. On a miss it uses the same held-class eligibility as the
offhand check. Require current NCUI1 identity, matching primary profile,
positive server skill and a native cap for an owned class at this level.
The raw value only opens the native branch. RoF2 reads its own value and
applies bonuses and the damage clamp once. The shared GetSkill stays stock.

The zone handles that packet in server-mods/code/zone/client_packet.cpp.
Client::HasSkill and CheckIncreaseSkill in client.cpp still govern ownership,
the random roll and the level cap. Do not train on OP_EnvDamage as well.
No new cap, free points, SQL, cache refresh, quest reload or game restart.

## DEV evidence

- The same pinned client landing path in eq-client-dll/tests/trainer-native.cpp
  gave 30 damage and zero practice sends before the fix. With skill 5 the
  new result is 25 damage and one send. An input of 5 gives zero and one
  send. With a 20% skill bonus the 30 becomes 24. Transport is stubbed.
  Controls include primary Monk, both extra slots, Rogue and Bard unlocks,
  zero skill, stale identity, mismatched profile and class release.
- tools/tests/test_multiclass_skill_progression.py compiles the actual zone
  handler and skill methods. Ten scenarios passed. At skill 5 a failed
  roll saves nothing and a successful roll saves 6 once. No roll at the
  level 51 cap of 260, after release or at untrained zero in this fixture.
- LocalDev has a level 50 ruleset. From E:/EQ_Local_Dev/akk-stack run
  `python -B <checkout>/docs/ops/safe-fall/dev.py` with the private Linux
  worker available. Its disposable test used 152 positive cap rows through
  level 60, the active 2/25/100 skill rules and all 1,600 combinations of
  levels 1–50, classes 1–16 and slots 2–3. No connected character was used.
- Build the x86 proxy with eq-client-dll/build.bat and tests/build-runtime-tests.bat.
  Run tests/verify-exact-client-patch-sites.ps1 -EqgamePath PATH and
  `python -B tests/test_runtime.py --eqgame PATH` from eq-client-dll.
  All 11 runtime tests, 254 equipment and 60 Monk timer checks passed.
  Run `python tools/generate-client-patch-catalog.py --check` at the root.
  In eq-launcher, Go preflight, manifest and nightcap-package passed with
  NIGHTCAP_TEST_EQGAME, NIGHTCAP_TEST_PROXY, NIGHTCAP_BUILT_PROXY,
  NIGHTCAP_PREVIOUS_CATALOG and NIGHTCAP_CPP_CONFIG_TEST. The previous
  catalog was correctly rejected for the new DLL.

## Release and recovery

[Signed candidate](signed.json) over game 2026121701. Pair dinput8.dll
0.14.6-dev with nightcap-patch-sites.json (133 sites). Keep the other 148
records, launcher controls and 54 prior notes. Private OVH staging under
/mnt/archive/nightcap-releases/safe-fall-20261217/client checked all 150
predecessor assets. Twenty publisher tests and two isolated publication
passes with synthetic service state succeeded. Use the pinned two-file
publisher under the deployment lock. Require unchanged service identities,
healthy game and DB and the expected channel. Verify the signed HTTPS
envelope, history, every file, desktop and starter. After publication use
a higher signed generation for corrections. Keep prior immutable files.

## In-game QA

1. Completely exit EQ and press Play after updating. On a Paladin with
   Monk in slot 2 or 3, check the positive Safe Fall value in Skills.
2. At full HP with no levitation or GM protection, use a small dry drop
   from a rock near the East Commonlands tunnel entrance. No NPC is
   required. Use a low-risk height that causes modest damage on a
   comparable character without Safe Fall. Heal between attempts.
3. Repeat at the same height. Expect less damage and occasional skill
   gains below cap. A low skill does not prevent all damage. Very short
   drops may trigger no practice. Camp and relog to verify persistence.
4. Compare a primary Monk and an untrained class at that spot. On a
   disposable DEV character only, release the sole granting class at
   the Ancient Chronicler. Expect no further benefit or practice.
   Verify ordinary offhand use and the Monk trainer with Monk held.

## Wiki review

[wiki.py](wiki.py) stages a private guide from the Restora release tree,
its 661-file manifest and a fresh destination. It updates Multiclass,
Combat, Features and Recent changes. No home, command, item, zone, numeric
catalog or Build Lab change. All 654 pages built and five Node suites passed.
The same three language checks failed on the predecessor and the new build
(existing Combat QA text, its search entry and a long Kunark equipment step).
The October 24 review backlog remains open. Keep the ledger and unrelated
candidate content separate. Public wiki publication is separate.
