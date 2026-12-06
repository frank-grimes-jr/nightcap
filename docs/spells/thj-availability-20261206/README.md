# THJ spell availability audit — December 6, 2026

The first pass reviewed all sixteen class lists, starting with fast heals. No
confirmed current-era fast-heal acquisition defect was found. No gameplay,
database, native binary, client, spell strength or custom content changes were
made. There is no gameplay package to install or restart for this audit.

## Scope and results

The pinned THJ archive supplies 2,956 documented class/spell rows, not a complete
or era-authoritative spell catalog. Fresh read-only captures from LocalDev and
production each contain 40,757 spell definitions, 11,719 scrolls, 33,306 merchant
rows, 866 relevant NPCs and their spawn gates. Original canonical class levels
are used instead of widened database compatibility fields. High-ID scrolls are
included; the initial restricted capture is retained but superseded by v2.

Each environment's comparison has 1,693 rows stocked by the matching class
merchant, 1,185 above the current level cap, 51 acquisition-review rows and 27
identity/class-review rows. These counts describe documentation rows, not unique
spells or complete in-game availability. See the [production matrix](production/class-spells.csv)
and [LocalDev matrix](local/class-spells.csv).

The [fast-heal check](fast-heal-verification.json) independently verifies 22
class/spell pairs through unconditional Classic East Commonlands class-vendor
paths on both servers. This covers Minor Healing, Light Healing, Healing, Salve
and Necromancer Corporeal Empathy. The latter is a sacrifice heal, not equivalent
to ordinary priest healing. The check selects instant-duration, single-target,
positive-HP spells with casts of at most 2.5 seconds. Pet heals, regeneration,
HoTs, songs, lifetaps and disciplines are separate sustain mechanisms.

The shared fast-heal progression covers Cleric, Druid, Shaman, Paladin, Ranger and
Beastlord without changing their class levels. Greater Healing remains unchanged;
its Ranger/Beastlord level57 access is not opened at the Classic level50 cap.
Existing direct-heal item scaling and sympathetic effects are unchanged.

## Remaining differences, in priority order

1. **Direct-heal interruption behavior:** THJ's March21,2025 notes exempt direct
   heals from ordinary melee interruption, while retaining movement/stun/silence
   interruption. Nightcap still applies Channeling to ordinary melee hits;
   captured Minor/Light/Greater Healing have uninterruptable=0. This is a separate
   behavior change requiring native hit/bash/stun/movement tests, not a missing
   spell or permission to set every heal globally uninterruptable.
2. **Spirit Salve6874:** historical THJ vendor access and Shaman39/Beastlord48
   documentation are supported. Nightcap has the Shaman39 definition, no scroll,
   and no canonical Beastlord ownership. Its explicit THJ Classic unlock remains
   unproven. A later approved retrofit must pair a scoped class-catalog override,
   zone and client DLL with the scroll/cache/vendor change. Do not widen class
   columns or infer a gate from the spell ID.
3. **Five other priest-heal scrolls:** Nature's Renewal6873, Healing Light6875,
   Forest's Renewal6876, Kragg's Salve6877 and Greater Healing Light6878 have no
   scroll. They cast in 3.5–3.75 seconds, so they do not fill a fast-heal gap.
   Retail retrofit evidence corroborates the first four, but THJ-specific Classic
   acquisition is not established. Greater Healing Light has weaker evidence.
4. **Future expansion acquisition:** preserve THJ's documented quest/reward routes
   and review the six other unusual spell rows, Rage Axe4947, and class-access
   differences before introducing new vendors. LDoN rewards and GoD/OoW removals
   must not become blanket Classic unlocks.

The 51 acquisition-review rows break down into eight Bind Affinity/Jolt aliases,
six generic discipline memberships, eighteen Berserker nonhub routes, one gated
Rage Axe, six missing priest-heal scrolls, six Bard placeholder chants and six
other unresolved spell identities. The 27 class/identity rows include nine
Shadow Knight pet variants, six Muzzle of Mardu memberships, three Paladin hammer
memberships and nine special/AA/custom cases including Beastlord Spirit Salve.
Alternate merchant rows are leads, not proof that every zone is reachable.
Travel Zephyrs already have high-ID hub/custom scrolls; preserve that content.
THJ Trickster's Visage17783 collides with a reserved local spell ID.

## Validation and boundaries

The capture is public gameplay data only; it reads no character records and does
not establish player purchase, scribing, casting or encounter acceptance. Each
table is a separate read, not a locked multi-table snapshot. The two environments
agree on all captured acquisition rows. Their only captured spell differences
are existing Volatile Mana Blaze11069/11070 duration formulas (LocalDev3,
production4). Both are retained verbatim in the verification receipt and untouched.

Regression tests reject later-era listings, restricted merchants, absent/locked
spawns and pet/duration heals misclassified as direct fast heals. The independent
source review and full source evidence are recorded in [SOURCES.md](SOURCES.md).
The archive's original forum links could not all be retrieved; mirrored developer
notes are identified as such. Historical tables alone never authorize additions.

For in-game acceptance, visit the East Commonlands class merchants on ordinary
Cleric/Druid/Shaman/Paladin/Ranger/Beastlord characters and held-class combinations.
Buy the listed scrolls, scribe early where permitted, and check memorization/cast
at canonical level and rejection below it. Release/re-add a class and verify
ownership gates. Repeat Necromancer Corporeal Empathy with its sacrifice behavior.
No new gameplay behavior is claimed from the static acquisition check.

Wiki impact: no released behavior changed. Equipment, Combat, Features, Commands,
home, numeric item/zone catalogs, release labels and Recent changes require no new
player release announcement. Preserve existing source/public publication gaps;
this audit does not publish the wiki or advance its historical review ledger.
