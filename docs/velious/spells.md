# Earned Velious spells and East Commonlands stock

[Regular OVH activation and owner QA status](release.md) supersede the pre-release installation status below.

December 26, 2026. Candidate for private QA. No shared installation or player acceptance.

## What unlocks

Complete **The Road to Velious** (9841) after **The Road to Kunark** (9840).
The server must also allow expansion 2. Keep the level cap at 60. Use the
[reviewed class list](../../config/velious-classes.csv) for exact spell IDs,
classes, levels, primary scroll IDs, prices and routes. Its 77 new class
assignments cover 67 spells, songs and disciplines. Thirty assignments gain
tunnel stock, 45 have drop routes and two use wizard quests. The original
361 Kunark assignments and the Classic compatibility list remain available.

Open a new merchant window after the final hail. Sellers use the existing
scroll or tome, with the same price formula and faction adjustments.

| Merchant | List | New stock |
| --- | --- | --- |
| Brynn Valeward | 99302 | Resistant, Divine Glory, Fearless, Holyforge, Celestial Cleansing, Sanctification |
| Sylwen Leafrunner | 99303 | Strength of Nature, Resistant, Fearless, Cinder Jolt, Trueshot, Greater Wolf Form, Weapon Shield |
| Neryth Duskblade | 99304 | Resistant, Summon Companion, Fearless, Unholy Aura, Leechcurse |
| Faelira Willowbend | 99305 | Chloroblast, Shield of Blades, Wildfire, Nature's Touch |
| Rilwen Silverstring | 99307 | Resistant, Fearless, Deftdance, Puretone |
| Astrid Winterhorn | 99309 | Chloroblast |
| Bimble Cogspell | 99312 | Valiant Companion |
| Frida Wolfkin | 99314 | Resistant, Fearless |

The seller's class identifies the list. Purchases do not require a level
or that specific class. Earlier sellers of the same item remain available.
Original class ownership governs learning. As in Kunark, players can learn
early. Having a spell in a book does not authorize use. Memorization, gem casts
and discipline activation still check held classes, level and personal progress.
A Wizard needs Velious for Improved Invisibility at 55. A held Enchanter still
qualifies at 50. Preserve non-book paths such as item clicks, procs and AA effects.

Iceclad, Great Divide, Wakening Lands and Cobalt Scar travel spells and the
five Stonebrunt port scrolls already have lower-level tunnel sellers. Keep
those lists intact. Check destination access separately from spell ownership.

## Decision evidence

- Read-only LocalDev PEQ on December 26 supplied the stock item IDs, type 20,
  scroll effects, original prices, compatible masks, seller identities and the
  16 ordered Classic slot digests. LocalDev had 1,747 Classic rows. The
  [verified Kunark predecessor](../ops/kunark-tunnel.md) adds 210. Never apply
  the Velious package to the Classic-only baseline.
- The generator checks the pinned [Kunark ledger](../../config/kunark-classes.csv)
  against the canonical class catalog and verifies each previously withheld
  assignment with the [December 6 archived class and scroll projection](../spells/thj-availability-20261206/production/class-spells.csv).
  Item masks and widened database columns cannot grant a class.
- Reviewed the prior private Kunark coverage table (`AllLevels.csv` under
  `artifacts/kunark-coverage-20261212`) and [EQ Spell Tracker](https://ysutoolbox.com/tools/spell-tracker).
  Source labels can differ. The [hybrid discipline list](https://wiki.project1999.com/Disciplines)
  and [Rushka's stock](https://wiki.project1999.com/Rushka_Deklamoor) help
  identify the Velious-era additions. Include the two shared disciplines for
  Beastlord as a Nightcap continuity choice. Preserve normal timers and costs.
- Existing expansion-2 drops support the level 55 and 60 spell lines, including
  [the early Velious spell roster](https://groups.google.com/g/rec.games.computer.everquest/c/bSotaKa9xS4).
  Keep Conglaciation of Bone and Dementing Visions tied to existing drops in
  Velious zones. Use the original Beastlord scrolls for Sha's Restoration and
  Spiritual Purity. The zone named in each drop row is one source. Some
  scrolls can already drop in Kunark. The use gate still checks Velious.
  LocalDev installed scripts `westwastes/The_Dragon_Sage.pl` and
  `skyshrine/Lawyla.pl` give quest scrolls 19469 and 19470.
- Keep the Ancient set on hold. Of the 16 zero-price scrolls 26608–26623,
  the stock expansion-2 drop join found only 26620. Keep uncertain later
  entries such as Circle of Seasons, Torrent of Hate and Deflection closed.
  No automatic grants, duplicate Heroic Bond, NPC edits, drops added, combat
  tuning or global spell changes. A PEQ join proves a route exists in data.
  Spawn availability, encounter difficulty and quest completion need play tests.

## Build and stage

From this checkout run the following commands.

```powershell
python -B tools/velious_spells.py --check
python -B -m unittest discover -s tools/tests -p test_velious_spells.py
python -B -m unittest discover -s tools/tests -p test_kunark_tunnel_stock.py
python -B -m unittest discover -s tools/tests -p test_kunark_classes.py
python -B -m unittest discover -s tools/tests -p test_personal_era_spells.py
```

Regenerate without `--check` only after explicit review of the roster and its
source fingerprint. Pair generated `common/velious_classes.h` and
`common/tunnel_kunark.h` with the rebuilt zone, including
`nightcap_progression.cpp`, `client_process.cpp` and `client_packet.cpp`.
Keep the signed client and item and spell definitions. This stock change by
itself needs no client download or new shared cache. Follow the overall era
release requirements for the rest of the build.

For an isolated SQL rehearsal, export the following read-only projection as
unheaded TSV. Use the local `mariadb:10.11` image. Run
`python -B tools/tests/rehearse_velious_spells.py PATH_TO_TSV`.
A checked-in example is `tools/tests/fixtures/velious-spells-classic.tsv`.
The disposable database has no network or persistent game mount. It stages
Classic, adds the exact Kunark predecessor and simulates item definitions
from the reviewed PEQ projection.

```sql
SELECT merchantid,slot,item FROM merchantlist
WHERE merchantid BETWEEN 99300 AND 99315 AND min_expansion=-1
ORDER BY merchantid,slot;
```

Use the MariaDB CLI for the anonymous blocks. For an authorized rehearsal on
a paired target, stop game writers, take a fresh backup, check the target
profile and apply [spells.sql](spells.sql) once. The transaction checks the
ordered Classic IDs, exact Kunark tuples, InnoDB, row counts and scroll
definitions. Verify 1,987 rows and all 30 new offers at min_expansion 2.
Both native display and buy check the effective era. Unknown extension slots
and wrong item IDs in Velious slots fail closed. Hidden slots remain reserved.
Restart with the paired build. Before reopening, the [guarded inverse](spells-rollback.sql)
removes only the exact new fixed offers. After activity preserve player books,
inventory, currency, progress and later additions. Investigate uncertain commit
state before any retry. Never pair the stock with a Kunark-only binary.

The December 26 disposable run changed 1,957 rows to 1,987 and restored the
exact original projection. Five controls rejected a missing Kunark predecessor,
changed price, changed Classic item, duplicate install and drifted Velious row.

## Owner QA

1. Use three ordinary characters in East Commonlands. Compare Classic, Kunark
   and Velious. Check Freya's Evasive and Brynn's Force as Kunark controls.
   Old windows and rejected purchases must not change currency or inventory.
2. On the Velious character reopen each listed seller. Check the table,
   charges, price and one purchase per seller. Sell a normal item back and
   check that buyback rows do not replace hidden fixed stock.
3. Hold Paladin in a secondary slot. Learn Divine Glory and Holyforge,
   cast and activate, then remove Paladin, camp and retry. Preserve the book,
   deny use without a matching class and do not charge timers on denial.
   Test the Wizard and Enchanter shared-ID case above.
4. Verify Aegolism through the Velketor drop route, Primal Avatar in Sleeper's
   Tomb, and both wizard turn-ins. Confirm that the tunnel has no new fixed
   stock for those rewards. Check legal travel for a qualified caster and
   blocked travel for a passenger without the credential.
