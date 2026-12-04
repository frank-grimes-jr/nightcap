# Item Attunement converts one AA point into item experience

Status: implemented candidate, December 3, 2026. No deployment or player acceptance.

The owner requested an AA that spends AA points on the item training in the Power
Source slot and selected the normal XP needed to earn one focused AA point as its
rate. Item Attunement has one free-to-unlock General rank and spends one unspent
point on each activation. It is usable by all seventeen supported classes,
including Cairnwright. It adds no passive power or changes to the legal combat AA
pool. The native catalog owns family 30202 / rank 49998 / string 50001; any content
identity or dangling-rank-chain collision fails catalog loading closed.

Convert `ceil((GetEXPForLevel(level+1)-GetEXPForLevel(level)) /
clamp(AA:LevelBasedPointsPerLevel,1,1000))` normal XP through the existing item-XP
normalization and tier advancement. A nonpositive rule or invalid level span
disables conversion. `AA:ExpPerPoint` represents fixed stored progress units and
is not the conversion amount. Allocation percentage, passive bonuses and XP
modifiers do not multiply this conversion. One activation consumes one point even
when the last quality needs less progress; excess at the final quality is lost.

Keep the existing exported two-argument combat award API. A private shared method
prepares the same metadata-preserving replacement for combat and paid training.
The connected session owns its wallet and pending XP, as in the canonical AA
purchase path. One multi-table InnoDB UPDATE guards the full saved item and durable
spent/expended accounting, then checkpoints the session wallet minus one, current
normal/partial-AA XP and item identity/progress together. Both pending earnings
and quest wallet debits are supported without a separate profile save.
Require autocommit, no ambient transaction, both tables InnoDB and no triggers.
Never retry an uncertain write. Publish memory and packets only after two-row
acknowledgment; quarantine on uncertain acknowledgment or publication failure.

Wallet-only edits outside a connected session cannot be distinguished from its
unsaved XP/quest changes. Administrative wallet corrections must be offline, as
for existing AA purchases; competing active sessions are unsupported. Durable
spent/expended drift is rejected rather than normalized by a profile save.

Converted points increment `e_expended_aa_spent`, making them permanent expenditure
that ordinary AA/class refunds preserve. A free unlock has no refundable cost.
The presentation spell is never cast. A one-second wire-only reuse marker enables
RoF2 Make Hotkey; ready packets carry no actual cooldown.

Alternatives: a charged expendable AA would separate buying the charge from item
training, so failed/changed items would need charge recovery and extra ownership
updates. A percentage-per-item-level rate would not preserve the owner’s chosen
normal-XP conversion. Separate wallet and inventory writes risk partial payment.

Implementation, checks, pairing, rollback boundaries and player QA are in
[the release candidate](../releases/item-attunement-20261203/README.md).

The December 4 visibility correction supersedes the original rank50001/type3 allocation. Original RoF2 enumerates only rank keys0..49998; type1 selects General. The pinned native-client regression proves the old failure and corrected list/tab. No old/new owners existed; deployment rechecked both while stopped. Family and signed string identities remain. Evidence and open player QA: [visibility correction](../releases/item-attunement-visible-20261204/README.md).

On December4 the owner confirmed visibility and requested all-points activation without confirmation. One click snapshots the whole unsigned wallet and converts points×the unchanged per-point XP in one atomic item/profile update. The entire wallet is spent on valid training, including final-quality overflow; invalid training spends nothing. Both cumulative counters must fit. The free rank and visible ID stay. [Implementation, pairing and QA](../releases/item-attunement-all-20261204/README.md).
