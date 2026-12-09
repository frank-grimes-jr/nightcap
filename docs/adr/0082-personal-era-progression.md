# 0082: Earned personal expansion progression

Status: implementation candidate; no progression deployment or player acceptance.

The owner chose full personal-era progression: zones, level cap, normal spells
and curated AAs. The server's released era remains an upper bound. Completion
never releases content for the server or changes another character's access.

The Road to Kunark is nonrepeatable Quest9840, offered by the Ancient Chronicler
at level50. Its parallel requirements are Nagafen, Vox, Master Yael and either
Innoruuk or Cazic-Thule, followed by speaking with the Chronicler. Phinigel is
excluded. There is no additional item, currency, XP or stat reward. Existing
custom quests and encounters remain unchanged. Kill credit begins after accepting
the quest; older title counters cannot prove the same eligibility conditions.

Only a successfully persisted completed_tasks row for this character, task9840,
activityid=-1 earns Kunark. Optional activity history and in-memory completion
are not credentials. Failed persistence retains a retryable task checkpoint.
The ordinary Quest window supplies progress/history. Live and historical
personal state must never be restored from an old database snapshot.

Credit requires a real committed death on the approved public spawn route, or
a verified personal committed Raid objective. Owned/charmed/generated copies,
Grind, remote/dead/GM recipients and direct task-update shortcuts cannot credit
the objective. Legitimate pet-assisted kills count. Eligible players must be
level50, alive, connected and within200 world units. Yael is public-only.

Era policy uses explicit Nightcap compatibility baselines. Current approved AA
ranks remain available at their existing minimum levels regardless of stock
expansion metadata. Current canonical normal spells usable by any class at1–50,
plus the two learned Cairnwright spells, remain permitted; held-class eligibility
and level checks remain separate. This is preservation of current authorization,
not a claim about historical EverQuest expansions. Books/early scribing are
preserved. Item, AA, proc, sympathetic and triggered spell execution is separate.

Each future release needs reviewed spell/AA additions, level cap and the next
quest credential. Missing manifests block declarative era promotion. This first
change defines the Classic credential for Kunark but does not invent every later
expansion's boss list or normal spell catalog. Before global era6, Yael's existing
0–5 availability also requires an approved obtainable legacy route.

Implementation uses a separate native module and generated pure policy, without
Client layout changes or client-download changes. Character-ID credential caches
are bounded and expire; only persisted evidence may advance them. A failed first
read grants no later era. Global release rules are evaluated independently.
Personal cap enforcement must not erase XP or forcibly delevel existing players.

Validation must cover persistence failures, all normal access paths, false kill
credit, Classic compatibility, global/personal mismatches, full Quest UI flow,
and preservation of custom systems. Feature→dev→test is authorized; promotion
beyond test requires the owner's approval for this new feature.
