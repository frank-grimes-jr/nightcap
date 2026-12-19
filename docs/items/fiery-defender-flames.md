# Fiery Defender flames

Game patch **2026121901** went live on December 19 at 14:31 UTC from
main `fa5610d04`. Fully exit EverQuest and select Play in the regular
Nightcap launcher. A running client retains its loaded equipment until
restart. No database update or server restart was needed.

## What changed

Fiery Defender and its Ascended version use IT160 in either grip. Its 24
points along the blade still use TFIRE2. The particle scale increases from
0.40 to 0.50 and the four-frame animation advances every 100 ms instead of
150 ms. These two values come from Fiery Avenger (IT62). Its moving stream
and Defender's fixed attachments are different. Matching two parameters does
not establish identical rendering or eliminate every source of flicker.

The change follows the IT160 appearance wherever it is displayed. The mesh,
textures, attachment positions, skeleton, Avenger, other models, item stats,
effects, right-click behavior, grip persistence and attack animations are
unchanged. An ornament that replaces IT160 keeps its own appearance.

## Build and verification

- `tools/fiery_defender_flames.py` accepts only the reviewed original RoF2
  `gequip.s3d`. `tools/client_gameplay_assets.py` writes its result to a fresh
  generation and includes the parameters in the audit. Use the NumPy version
  in `tools/classic-robes-requirements.txt` for the full build.
- `tools/tests/test_fiery_defender_flames.py` checks the output with an
  independent PFS reader limited to native 8 KiB blocks. It compares all 853
  entries against the original with exactly two fields changed in
  `gequip.wld` at offsets 58400 and 80628. The reference check traces the
  sprite and particle cloud to IT160 alone. The archive hash guard rejects
  unknown inputs and repeat patching.
- From `tools`, include that folder and `tools/tests` on PYTHONPATH. Run
  `python -B -m unittest test_fiery_defender_flames test_classic_model_pfs test_client_gameplay_assets test_paladin_weapon_grip test_paladin_grip_animation test_paladin_grip_preflight`.
  All 25 tests passed with the stock archive present. Set
  `NIGHTCAP_ROF2_SOURCE` to the original client folder on other machines.
  Confirm the archive tests ran before packaging.
- From `eq-launcher`, `go test ./cmd/nightcap-package ./internal/manifest ./internal/installer ./internal/preflight`
  passed with native Windows file operations. The packager requires
  `gequip.s3d` in the audited inventory. The installer already supports this
  archive type. No additional proxy, game binary or server update is needed.

## Production verification

Dev and test received `83d655354` with the separate Packwell work left on
those branches. The main release adds only `gequip.s3d` to the previous
inventory. Both the public channel and the OVH copy were checked against
the signed production manifest. The launcher desktop stays at 2026121705.
The starter, public guide and all five services stayed unchanged.

On an isolated copy of 2026121705 the production installer downloaded just
the equipment archive. The second inspection found a current installation.
All 151 file digests matched. The executable and client settings stayed
unchanged. See the [production receipt](fiery-defender-flames-live.json).
The offline QA and public channels have distinct trust keys and manifests
despite sharing a release number. Keep their client folders separate.

## Visual QA

Use the separate launcher in
`E:/EQ_Local_Dev/artifacts/defender-flames-20261219/local-qa/nightcap-launcher-qa.exe`.
It uses its own launcher state and a separate client with local login.
The QA signature expires January 18, 2027 at 14:11 UTC. The controller
installed and checked release 2026121901. All 151 files matched after
installation. The package verified 133 patch sites. The regular session was
left running, so native startup, rendering and player acceptance remain open.

1. Fully exit the client before updating. Use the regular launcher for
   production or the isolated launcher for local testing. Confirm the
   correct folder and release above. Select Play.
2. Compare Fiery Avenger and Fiery Defender at the same camera distance.
   Inspect the guard, middle and tip while idle, walking, turning and attacking.
   Look for a continuous flame across the blade without large gaps or flashes.
3. With the offhand empty and out of combat, right-click Defender to switch
   between 2HS and 1HS. Verify the same blade and flame in both grips. Check
   the existing values and attack skill for each grip. Try a shield in 1HS.
   Remove it before switching back. Zone and relog to verify persistence.
4. Repeat with Ascended Defender. Check an unmodified weapon as a control.
   Leave the existing grip and combat balance tests in place.

## Release safeguards

Both public channels reported 2026121705 during preparation. The production
package retained all 150 game file hashes, URLs and both retirement entries.
It added only `gequip.s3d`. The full regeneration differed from that release
in six unrelated files (spell text, database strings, two character archives,
Inventory and Pet Info XML). The signed predecessor bytes for those files
were retained. Future updates must preserve the equipment archive. Sign
against the current channel and avoid publishing the complete raw generation.
No zone reload or character edits are involved.

| Evidence | SHA-256 |
| --- | --- |
| Original equipment | `e0d2ea58addb93e8170b299301adfb9f39feb6e36e73af991cefc3fb5e5a0c43` |
| QA equipment | `c6d20dddbd07d895a048b3e64d629b2a901f2aeb529f8e816ad349bc879b22d3` |
| QA manifest | `8b96e2ed71884e965d4ee6d12d28facea2032ea7f30a99eb8904ee30b23caef9` |
| QA launcher | `04274b1e4add51266ccbf6c0864e6e8478a527c5c0ce926f0a2b1e47b9b2bc0e` |

To leave local QA, close the test client and use the regular launcher.
For a published rollback, ship the reviewed original archive explicitly
in a higher signed game release. Omitting an entry cannot restore its bytes.

## Guide review

The private guide under `artifacts/defender-flames-20261219/guide/wiki`
extends the December 18 Hate Grind guide. Only the Paladin page, Recent
changes and search differ across 661 files. The appearance changes no
commands, equipment values, quest steps, feature rules or home summaries.
All 654 pages built. Five Node suites passed. Three inherited language checks
remain open for Combat and Kunark equipment. Preserve the existing source
review backlog. The guide is unpublished.
