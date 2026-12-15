# Kunark combat corrections · December 15, 2026

[Scorecard](followup-summary.csv) · [Per-fight measurements](followup-trials.csv) · [Earlier protocol](paired.md)

Keep all six bosses unchanged. No shared unlock, gameplay edit, release, client
pairing or public wiki change. All results are private automated QA. The first
1,740 exploratory runs were excluded after the equipment audit.

## Corrections and method

The level 60 Paladin/Warrior/Monk projection uses the captured 20 worn items,
socket contents and saved one-handed Fiery Avenger (611050, 30/30) with shield
611552. The previous 22/30 used the item's default 66/44 despite the shield.
Use **16/30** instead. The Berserker's 84/50 Executioner's Blade now stands
alone. The ordinary fixture has no proof of Twin Grip at equipment load and
rejects two-handed combinations with an offhand. The helm comparison includes
a separate refit restoring the compatible type 22 augment.

89 plans × six original VP dragons × seeds 11–15. Each fight runs native
single-NPC combat for up to 900 simulated seconds in 50 ms steps. No adds,
network latency or human input. The worn projection starts without prebuffs.
Class controls use their own focused Warrior/Cleric loadouts. Compare changes
within each family. Five samples per boss give directional evidence only.
Checked native purchase records, costs, requested subsets, level and era
for 876 distinct ranks across the series. Worn spent 3,402 on 851 ranks.
Removed ranks were not respent. Budget labels can exceed actual spend.

| Projection | Silverwing | Phara Dar | Xygoz | Druushk | Nexona | Hoshkar | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Worn | 4 | 4 | 0 | 4 | 0 | 4 | 16 |
| Wrist | 5 | 5 | 0 | 5 | 1 | 5 | 21 |
| Pre-VP | 5 | 5 | 0 | 5 | 5 | 5 | 25 |
| Pre-VP plus crown | 5 | 5 | 2 | 5 | 5 | 5 | 27 |

## What changed the outcomes

1. **AA selection and Monk cadence.** Worn won 6, 10, 21, 19 and 16 at
   2,400, 2,800, 2,999, 3,200 and 3,402 spent. Adding nine points in Holy
   Shield to the 2,800 set gave 15. Adding 50 in Combat Agility and Combat
   Stability separately from Holy Shield also gave 15. Omitting Holy Shield
   from the 2,999 set gave 14. Removing both defensive lines from worn gave
   five. No universal breakpoint follows. The 200-AA Monk control won 30 at
   485 DPS with 43,509 special starts across 30 fights. Removing Master Wu
   gave 29 at 373 DPS. No Mend still gave 30. Spacing special starts by at
   least one second gave 23 at 279 DPS and Flying Kick alone gave 18 at
   267 DPS. Validate input cadence with a connected client first.
2. **Melee sustain.** The 500-AA Rogue won three with frontal Backstab,
   zero without it, seven reserving 3,500 mana and eight with a 2,800 reserve
   and Greater Healing at 55%. The 403-AA Berserker won five, three without
   Frenzy and ten with either a 3,500 reserve or Greater Healing alone.
   Suppressing offensive casts also gave ten. Test healing priority before
   adjusting skill coefficients. No guaranteed rear positioning assumed.
3. **Shaman and pets.** Shaman won three. Advancing timers on accepted casts
   gave two, removing Cannibalize from that gave three and skipping Bane of
   Nife instead gave ten with nine timeouts. Cannibalize uses rose from 355
   to 748 in the last comparison. Isolate cast opportunity and mana cost
   before changing DoTs or slow. Pet healing below 55% with owner above 70%
   and mana above 1,500 raised Magician pet uptime from 43.7% to 78.1%
   (five to eight wins) and Beastlord from 31.3% to 76.6% (seven to six).
4. **Lifetaps.** Private instrumentation measured HP immediately around the
   native tap heal. Deflux/Splurt produced 1,388 taps, 3,789,084 damage input,
   27,297,711 requested healing and 2,544,424 restored (9.3% of request).
   Both normal and non-compounding won 25. Disabling only the extra direct
   damage gave 12, only the special mana discount gave six and suppressing
   tap healing gave eight. Removing compounding, bonus damage and discount
   together gave three. These are diagnostic switches only. Measure effective
   healing per mana across spell lines before any tuning.
5. **Progression.** Arms gave 19, one wrist 21, both 20, both plus helm 18
   and the refitted trio 20. At 1,000 and 2,000 spent, worn won zero each
   while Deepwater plans won ten and 18. The pre-VP set adds raid rewards.
   Starting from the crown plan, adding the ear retained 27. The cloak
   reduced haste from 151 to 136 and DPS from 2,767 to 2,086 with 25 wins.
   The blade alone or the combined swaps also gave 25. Check haste and focus
   coverage before replacing a slot. Test Xygoz with realistic inputs next.

## Verification

Run `python -B docs/qa/kunark/check_followup.py` and `check_paired.py` in
the same directory. The offline checks cover matched rows, results, resolved
hands, spend controls, pets and direct healing. Private captures and probe
switches remain local. The fight probe used the narrower grip guard. Six
linked smoke cases separately checked the revised native equipment loader.
The wider balance suite passed 348/353. Five archived AA evidence tests
flagged documentation hashes on files byte-identical to the parent commit.
Keep those pins under separate review. Restored the measurement cache and
removed synthetic rows. LocalDev reported expansion 0 and both caps 50.
No connected-player acceptance or production validation is implied.
