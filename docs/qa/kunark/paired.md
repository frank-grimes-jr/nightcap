# Six-dragon paired trials · December 15, 2026

**Correction.** The [follow-up](followup.md) supersedes results involving
Fiery Avenger with a shield, Executioner's Blade with a shield and the
unrefitted Deepwater Helm. The historical probe matched IDs and sockets but
lost saved grip metadata and allowed an illegal hand combination. Retain
these rows only for historical comparisons. Do not use the 22/30 baseline.

**Private QA only. Keep encounters unchanged.** The strongest follow-up is a
matched AA purchase-order study for Paladin/Warrior/Monk with the same gear.
Class, resource and damage differences are large enough to change the apparent
difficulty of the same boss. No gameplay, NPC, Classic, custom content, shared
era, live character, release or client changes. No public wiki impact.

## What was measured

[Scorecard](paired-summary.csv) · [Loadouts](paired-plans.csv) · [3,570 fights](paired-trials.csv) · [55 practice controls](paired-practice.csv)

119 level 60 plans, each with seeds 11–15 on each original VP dragon. Same boss
positions and definitions, trained skills, synthetic 50 ms clock, native NPC
AI, one opponent, 900 second limit. 880 victories, 2,539 deaths and 151 timeouts.
Repeated builds and paired seeds make totals unsuitable for a population win
rate. No adds, connected clients, regeneration between pulls or scripted
full-zone sequences. All 16 classes appear as members of combinations.
No Venril rematch.

The equipment baseline is the December private QA inventory capture, slots
1–20, including their actual socket contents. The level 60 projection has
Paladin, Warrior and Monk, Greater Healing, Mend, Monk specials and no
prebuffs. The item parked in training slot 21 is a breastplate and cannot
be equipped there. We excluded that input and repeated its entire series.
There was no new player inventory read. Baseline AA replay matched all 3,402
purchased points. The 604 expended points provide no purchase budget.

The probe required native CanPurchaseAlternateAdvancementRank before each
SetAA, tracked cost, checked the returned inventory and compared every seed's
purchases with the other runs in its plan. All 885 distinct purchased ranks
passed the generated level and personal era tables. Database costs agreed for
884 ranks. Rank 49998 is the zero-cost Item Attunement entry defined in
server-mods/code/common/item_xp_aa.h. Unavailable rank requests were skipped.
Selected offensive lists spent 487 points on Monk, 437 on Ranger and 403 on
Berserker at a requested 500. These are list limits, not global class ceilings.
The 200-point defense series prioritizes available Stalwart Endurance,
Natural Durability, Combat Stability, Combat Agility, healing and spell
efficiency. Rogue and Ranger prioritize positional or archery ranks first.
The broader 500-point variants include utility ranks. Neither order claims
optimal player decisions.

## Equipment and AA sensitivity

Each cell below counts wins across 30 attempts. The lower budgets use
defense-first subsets. The last column replays the character's actual ranks.

| Equipment | 200 | 500 | 1,000 | 2,000 | 3,402 |
|---|---:|---:|---:|---:|---:|
| Captured equipment | 0 | 0 | 0 | 0 | 22 |
| Deepwater, healing scales and diamonds | 0 | 0 | 6 | 21 | 25 |

An independent offensive purchase order got 2/30 in Deepwater at 500 and
0/30 in captured gear. Avoid inferring a point requirement. Test individual
ranks, mitigation, heal completion and melee uptime across the gap. The
baseline 22 wins were five each on Silverwing, Phara Dar, Druushk and Hoshkar,
two on Nexona and zero on Xygoz.

| At 3,402 points | Wins | Change from captured gear |
|---|---:|---|
| Worn | 22 | Original 20 items and fitted augments |
| Ascended comparison | 24 | Higher quality on twelve lower-tier pieces |
| Early dungeon pair | 20 | Polished Deepwater arms and one wrist |
| Pair and helm | 19 | Compatible augments retained |
| Deepwater | 25 | Six major Ascended armor pieces with healing scales and diamonds |
| Pre-VP | 25 | Add Undead Dragon Sinew and Cloak of Piety |
| Partial VP | 27 | Replace helm with Crown of Rile |
| Mixed VP | 25 | Add Shroud of Veeshan, Yunnb's Earring and Scimitar of Lifestealing |

These loadouts use the same captured core, including existing special items.
They measure replacements, not a fresh character's acquisition route or best
in slot. Partial VP won two Xygoz attempts. Preserve useful early alternatives
and investigate losses of installed augments and effects before upgrading
dungeon stats. Do not make the Crown mandatory on this evidence.

Six type 22 diamonds raised displayed HP from 8,519 to 10,527, mana from
5,560 to 7,510 and Healing Amount from 335 to 395. Thoughtpearls took
Spell Damage from 160 to 220. Healing and hybrid won 25 each. Empty type
22 and melee won 23 each. All retained the six type 7 healing scales.

All 76 reviewed families retained the same socket layout, click, slot, class,
race and item type across four qualities. Vibrating Gauntlets of Infuse have
only the third of these three sockets. Their focus and Crown of Rile change
from none to Spell Haste III above Normal. Native inventory and XP tests
passed. The training path checks occupied slots and restrictions on replacement,
while the plain donor check rejects augments. Connected upgrade, zoning, death
and relog with occupied sockets remain open.

## Combat findings

- With no positional AA the Rogue produced zero frontal Backstab damage.
  Chaotic Stab enabled 16,829 damage in five two-minute stationary controls.
  With Triple Backstab as well, frontal damage stayed 16,829 and rear
  damage reached 67,834. The focused Fester setup won 3/30 at 500.
- Ranger practice damage rose from 16,520 to 32,003 with Archery Mastery III
  and Endless Quiver. Waiting up to 15 seconds before approaching the dragon
  produced the same 1,644 total bow damage as the ordinary AA opener across
  30 fights. The boss can close the gap. Neither trial models continuous kiting.
- Executioner's Blade won 9/30 at 403 focused points against 3/30 with the
  original weapon. With offensive spells withheld at 200, Rogue and Berserker
  timed out 24 and 28 times respectively. Both lost all remaining pulls.
  Compare sustained weapon damage, specials and recovery time next.
- Monk melee specials took the basic setup from 1 to 24 wins. The focused
  200-point setup won 30/30. Check the interaction of skill timers, ripostes,
  Master Wu and Mend before applying any general melee increase.
- Bard/Cleric/Necromancer with defensive priorities improved from 8 to 15
  wins with songs at 71.6% mean uptime. Without Warrior or Cleric, Shadow
  Knight, Paladin and Ranger with Shaman/Necromancer won 18, 16 and 14.
  The analogous Bard combination won zero.
- Defensive Warrior/Cleric/Necromancer won 25/30 with Deflux and Splurt.
  Substituting Reckoning for Deflux yielded zero. Healing recorded on the
  same simulation pulses as a landed Deflux accounts for 69.6% of logged
  healing. The ledger uses an unknown spell ID for healing. Coincidence
  cannot attribute all of those heals or isolate damage from sustain.
- With defensive AAs, active Greater Healing on the pet increased time alive
  from 43.7% to 78.1% for Magician and 31.3% to 76.6% for Beastlord. Wins
  moved from 5 to 8 and 7 to 6. Care requires pet HP below 55%, owner HP
  above 70% and more than 1,500 mana. The stricter 35/85/3,000 alternative
  used the basic allocation. Pet care counts accepted starts.
- Defensive Shaman won 3/30 with 345 Cannibalize II starts and roughly 42%
  average slow coverage, 2 without Cannibalize and zero without the slow.
  Enchanter won 5/30 with the defense list. The basic Cripple comparison
  produced no wins in either arm. Charm and manual control remain untested.
- Wizard Lure of Lightning averaged 1,827 damage per positive damage event
  without Improved Damage IV, 4,085 with the scale, 4,055 with Ghostly Robes
  and 4,070 with both. Wins were 0, 13, 7 and 7. No duplicate multiplier
  appeared. The chest swap also changes HP, mana and healing. Test a single
  source before attributing a loss to focus behavior.

## Reproduction and follow-up

Run `python -B docs/qa/kunark/check_paired.py` for coverage, pairing, AA,
equipment and ability checks. Regenerate the scorecard with
`python -B docs/qa/kunark/paired.py`. Numeric set and AA identifiers denote
identical equipment including augments and identical accepted rank sets
respectively. Class numbers follow EQ class IDs. The damage_iv column counts
the two reviewed source IDs. Mana_low is percent of samples under 200 mana.
Pet damage is non-player source damage in the single-opponent ledger.
The same configuration can appear in separate comparison series.

Run `python -B docs/qa/kunark/check_paired_private.py` on the original checkout
to compare the source snapshots, actual purchases and tier metadata.
The private round8 directory retains the original inputs and accepted rank
lists. Keep them local. Apply paired-harness.patch with --unidiff-zero only
to the private review7 probe copies. It expresses the Monk profile exception
at the rejection guard instead of repeating the full private policy line.
The native test also searches 16 headings for line of sight and a traversable
75-unit Ranger pull. A blocked Xygoz opener was discarded and both arms rerun.
Stationary bow controls use open space in the practice zone. The harness
does not alter client abilities, boss data, AA prices or player records.
Item cache 3f70dfaf9af1, zone input 989fc70866f5, probes 36ce717f06eb and
699ce8f25d04. Raw inputs and traces require the original isolated fixture.

Next, record complete connected pulls with adds and player movement. Verify
frontal and rear combat, stationary and moving archery, sustained pet care,
duplicate focus and actual armor upgrades in game before a release decision.
No gameplay change requires reload or client pairing. The wiki check reports
existing source drift. No ledger advance or publication.
