# Matron Restora at the Classic and Kunark caps

December 17, 2026. Main 05cf6464a is live on OVH for owner QA. The
[public guide](https://wiki.nightcapgame.org/tunnel.html#blessings) is updated.
See [release checks](release.json). Player acceptance remains open.

## Hails and eligibility

NPC 999237 uses `server-mods/quests/ecommons/Matron_Restora.pl`. Keep the legacy
`poknowledge` copy identical. No new spawn. The hail uses one combined HP/AC
spell, plus an independent armor spell at the two caps. Spirit of Wolf applies
at every level. No changes to paid XP, class permissions, pets or global stacking.

| Level | HP and armor | Extra armor | HP regeneration | Mana regeneration |
| --- | --- | --- | --- | --- |
| 1–9 | Courage | — | Regeneration | Breeze |
| 10–19 | Skin like Rock | — | Regeneration | Breeze |
| 20–29 | Daring | — | Regeneration | Clarity |
| 30–39 | Skin like Diamond | — | Regeneration | Clarity |
| 40–49 | Skin like Nature | — | Chloroplast | Clarity |
| 50–59 and fallback | Skin like Nature | Guard | Chloroplast | Clarity |
| 60 with earned Kunark | Natureskin | Armor of Faith | Chloroplast | Clarity |

Only a level 60+ hail queries credit, and only when Expansion:CurrentExpansion
is at least 1. Follow the Waypoint Master and zone/nightcap_progression.cpp.
Require a committed completed_tasks row for this CharacterID, task 9840,
activityid -1. A missing rule, missing credit, invalid character or failed read
selects the Classic set. No cached claim, account inheritance, GM exception or
task write. Native prepared execute returns void. Recheck on every eligible hail.
This gates grants. It does not purge existing buffs or teach anyone a spell.

## Balance evidence

LocalDev was Classic 0/50. Its spells_new rows supplied the fixture in
[spells.csv](spells.csv). Each cell holds the one-based slot, effect ID,
base, formula and maximum. Recheck all 12 slots on the target before rollout,
omitting 254 and the zero-base, formula-100 CHA spacers. Verify that
Spells:AlwaysStackSpells has no overrides for these spells. Natureskin 1559
is an allowed level 57 Druid spell in config/kunark-classes.csv. The other
grants are Classic. The bot makes the Kunark upgrade available at the cap.

| Plain self-cast, no focus | Max HP | Raw spell AC | HP per tick | Mana per tick |
| --- | ---: | ---: | ---: | ---: |
| Old 50–60 | 250 | 55 | 12 | 9 |
| New 50–59 or fallback | 250 | 120 | 12 | 9 |
| New earned 60 | 400 | 150 | 14 | 9 |
| Earned 60 with Shield of Words, Regrowth and Clarity II | 400 | 170 | 24 | 11 |

- The previous cleric and druid effects competed in slots 1–3. Keeping the
  winning line preserves ongoing values below 50. Courage keeps the first
  tier's initial heal. Removing redundant casts can reduce one-time healing
  on a hail. Restora is a buff service, not a repeatable double heal.
- Guard and Armor of Faith use slot 4. The AC delta at 50 is 65 raw,
  or roughly 16–22 before soft caps. At 60 it is 95 raw over the old bot,
  roughly 24–32. See Mob::ACSum in attack.cpp for class divisors and soft
  caps. Do not expect a matching increase on the character sheet.
- At 60, Natureskin replaces Fortitude or Heroism. It matches Heroism's
  400 HP and 65 raw AC and adds 4 regeneration. Against Fortitude and
  Shield of Words with the old bot, the new package adds only 60 HP,
  5 raw AC and 4 HP per tick. Stronger armor, Regrowth and Clarity II
  remain upgrades. Hails explicitly preserve higher mana ranks because
  Clarity and Clarity II can tie at 9, including at levels 52–53.
- Nine saved plans from obtainable, summit and step cover 270 prior fights,
  each with six dragons and seeds 11–15. Paladin/Warrior/Monk spans Normal,
  Polished and Exalted gear. Prepared Warrior/Cleric/Monk covers 800 and
  1,200 ms. The step plans include Mage, Monk, Necromancer and Rogue.
  The 150 HP difference is 1.77–2.02% of their starting HP as a scale
  comparison. Preparation overlaps. These are not fresh kills, forecasts
  or evidence of effective healing. No raid tuning or unrestricted AA.

Run from the gameplay checkout.

```powershell
perl tools/tests/restora.t
python -B docs/ops/restora/check_balance.py
perl tools/tests/kunark_waypoints.t
perl tools/tests/test_goldwind_retired.pl ./server-mods/quests/ecommons/Magus_Goldwind.pl ./server-mods/quests/poknowledge/Magus_Goldwind.pl
python -B -m unittest discover -s tools/tests -p 'test_kunark*.py'
```

219 Perl checks passed, plus 10 waypoint checks and the retired Goldwind
test. 22 Kunark tests passed here. The remaining private adapter test passed
against the identical workflow and retained round 19 exports in the Kunark
checkout. The saved-evidence audit also passed its available checks.
The local evidence directory `E:/EQ_Local_Dev/artifacts/restora-20261217`
contains verify_native.py, spells.tsv, verified.log and quest.tap. The
isolated C++ check ran 2,614 comparisons using the actual CheckStackConflict,
CalcSpellEffectValue_formula and common spell helpers with stubbed unrelated
zone services and ordinary caster levels. It used Perl hail output at 1–60
with and without Clarity II. This is not a connected zone or a raid test.

## Activation, rollback and in-game QA

The owner approved promotion to main, OVH activation and public wiki
publication. Before activation the Kunark expedition image matched, the
rules showed expansion 1 with both caps 60, the stack exception list was
empty and all 25 spell rows matched. The running zone binary contained
the Perl bindings. Both previous scripts matched the parent after newline
normalization. Preserve their individual bytes for recovery.

With zero players connected, the release locked deployment and GM writes,
saved both originals, installed the Git blobs by atomic replacement and
checked Perl syntax and host/container hashes. The supported global quest
reload preserved timers. Observed 12 aggregate acknowledgments and no
quest errors. All five services and 15 native processes retained their
identities and start times. No database, binary, cache or client update.
LocalDev was not changed.

For recovery, hold the same locks and check both installed hashes against
release.json. Verify original-ecommons.pl and original-poknowledge.pl in
/opt/nightcap/releases/restora-20261217-v1. Restore the matching files
atomically with their permissions, then reload quests without resetting
timers. Verify both copies and the reload log. Do not kill an OVH worker.
Ordinary buffs can outlive a script change. Click them off for a clean
retest. Do not delete saved character buffs.

1. Hail Matron Restora in the East Commonlands tunnel near /loc
   -1586, -197, 3.75 (Y, X, Z) on clean characters
   at 9/10, 19/20, 29/30, 39/40 and 49/50. Check the table, actual HP and
   regen over several ticks, then re-hail. No duplicate lines or loss of HP
   from a competing cast. At 50 verify Guard and Skin like Nature coexist.
2. On isolated fixtures compare 59 with credit and 60 without credit, with
   only four objectives complete and with another character's credit.
   All get the Classic set. Confirm the same on a closed release. Never
   change shared rules or give a live character test credit.
3. Finish The Road to Kunark at the Ancient Chronicler, reach 60 and hail
   Restora. Verify Natureskin and Armor of Faith replace the prior pair.
   Re-hail, zone and reconnect. Inspect the effects as well as the icons.
4. Hail with Clarity II at 52–53. At 60 check both cast orders with
   Shield of Words or Aegis, Regrowth and Clarity II. Verify stronger
   ranks survive, then check a full buff bar and the normal death/re-hail
   path. No platinum, XP, pet or spellbook changes from the hail.
5. Compare old/new hails on matched solo pulls in Sebilis and on Xygoz
   and Nexona in Veeshan's Peak. Keep gear, legal spent AA, pet, preparation
   and tactics fixed. Compare damage taken, time, mana and outcomes on
   a melee trio and a caster trio. Hold promotion if free buffs erase a
   preparation advantage or let an undergeared build bypass the encounter.

## Wiki review

[wiki.py](wiki.py) stages a private copy of the published Kunark v2 source.
Run it with the verified stage parent (containing wiki, config, tools, docs
and server-mods) and a fresh destination. Build from the new wiki directory.
Reproduced 661 predecessor hashes. Changed only Tunnel, Getting Started,
Features, Multiclass, Personal Progression, Change Log and the search index.
Home already links to the guides. Commands, catalogs, generated zones,
items and Build Lab are unchanged.
654 pages built. All five Node suites passed. Both builds passed 21 of
24 Python tests. The same nine pages and search entries contain old status
terms and the same one sentence in kunark-equipment exceeds the limit.
The October 24 refresh ledger still requires broader review.

The locked updater published 20261217-restora-v1 over
20261217-kunark-expeditions-v2. All 16 Linux tests passed. The updater
rehearsed rollback and verified protection of private downloads and service
identities. Chrome verified all 661 HTTPS files plus the homepage, search
and the Features link to Restora. The six pages passed at 320, 360, 768,
1024 and 1280 pixels. The retained source is
`E:/EQ_Local_Dev/artifacts/restora-20261217/release/wiki`. Check the
manifest in the parent artifact directory before the next release.
For a content rollback use the locked pointer procedure in
[the wiki runbook](../nightcap-wiki.md) with the verified predecessor.
