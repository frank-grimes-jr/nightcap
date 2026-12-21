---
name: nightcap-kunark-qa
description: Continue Nightcap private Kunark testing, investigate and fix confirmed regressions, run six-dragon Veeshan's Peak (VP) trials, audit progression, gear, legal AAs and combat timing, or resume interrupted QA. Use on requests like "continue Kunark", "tackle the next five", or "retest the dragons".
---

# Continue Kunark QA

This public edition covers offline review only. A status or evidence-only request ends after inspection. For continued testing, propose matched experiments and identify the inputs needed to reproduce each claim. Record gaps without initiating any service or changing a realm.

## Run the agent team

For a full investigation, the main agent takes the kunark_director role by reading profiles/kunark_director.toml. If already delegated as that director, coordinate directly. Never spawn a second director. A status request only needs inspection.

When authorized to delegate, use the following specialist split. Start the relevant named subagents with a shared brief containing the checkout, HEAD, dirty inputs, latest study paths, question, protected scope and requested evidence. Use kunark_equipment for gear, kunark_aa for legal spend, kunark_combat for rotations and kunark_encounters for boss outcomes. Use all four on full cycles. Respect the available thread limit. Queue remaining roles in waves. If a named type has not loaded, use a default subagent with the corresponding profiles/*.toml instructions and the same read-only limits. If capacity is exhausted, perform pending checks sequentially and disclose any loss of independence.

Only the director may edit or operate the private realm. If delegated, the parent retains oversight and explicitly transfers exclusive ownership before any service or fixture work. Check external activity before setup. The batch lock only covers the batch. Keep ownership through restoration. Analysts receive frozen evidence and never touch the realm. On a revision or input change, repeat affected work against a single consistent snapshot.

After results and cleanup, give kunark_auditor a fresh context with the raw evidence and acceptance criteria. Collect its independent counts before sharing the conclusions for comparison. Resolve failures, repeat affected trials and resubmit. Include outstanding UNVERIFIED claims in the report. Preserve evidence-only, native, connected and deployment boundaries. Do not ask the owner to arbitrate ordinary analyst disagreements.

## Reconstruct current state

Use nightcap-development, its public operations reference and checkout AGENTS.md. Locate the newest relevant checkout with git worktree list, starting at the selected Kunark source checkout. Inspect HEAD, dirty files, docs/qa/kunark/README.md, latest linked studies, current user direction, active scratch processes and newest artifacts/realm/balance/round* files. Prefer current evidence over round numbers. Resolve already-tested leads before scheduling. If a worker owns the scratch pair, continue offline, coordinate through its receipts and wait for safe access. Never reset another run.

For the archived sample, run from the engineering branch. Let $runner point to skills/nightcap-kunark-qa/scripts/run.py. Use Python -B with assertions enabled.

~~~powershell
python -B $runner audit
$qa = 'study'
python -B $runner plan --plans "$qa/step-plans.csv" > matrix.json
python -B $runner verify --plans "$qa/step-plans.csv" --trials "$qa/step-trials.csv" > score.json
~~~

Use PowerShell 7 and redirect to a unique private run directory. Substitute the current study for step (reference fixture). Check exit codes. Audit runs unittest suites plus standalone checks and available private snapshots. Inspect reported omissions. For relocated exports pass --snapshots with a JSON map of ordered absolute directories. equipment and original_peak take the initial realm export, progression takes current then progression, earned takes progression then rewards/installed, pacing takes encounters then pacing/current. combined and raid_trials consume specific raw worker layouts and can write files. Run those exporters only in matching isolated copies when reproducing those historical studies. Never label saved checks as new combat.

## Design and investigate

1. Record each hypothesis, single varied input, matched control, expected measurement and stopping criterion in the private run ledger. Start from the most recent unresolved items. After step these included intermediate Exalted slots, Xygoz opener versus rescue threshold, Nexona fire resist at fixed HP/AC, Shaman slow with/without Malo and broader tank/utility foundations. Supersede with later findings.
2. Audit original VP, access, raid prerequisites, quests and rewards in documented order (original-peak, progression, earned, pacing, combat, sustain and subsequent studies). Check stock version-zero routes, positive drops, NPC/door state, lockouts, recipes, epic hand-ins and spell/class permissions where implicated. Use tools/tests/test_kunark_*.py and matching Perl/Lua/native checks for changed systems. Preserve Classic controls, custom content and earned power. Verify the current era first (December 17 production uses earned Kunark, task 9840, 1/60/60). Change boss tuning only in explicitly requested private experiments. For pre-VP use docs/qa/kunark/pre-vp.md and run check_pre_vp.py there. Keep captured Palwar separate from progression and compare paired outcomes outside Prince as well as the whole tier. Confine era fixtures to isolated scratch. Never grant shared access or promote from these results.
3. Freeze step-plans.csv-compatible inputs. Validate race, all held classes, level, slot, LORE, augments, tier and obtainable pre-VP sources against actual exports. Check AA ownership, expansion, ranks, prerequisites, conflicts and costs against the curated catalog. Report actual spend and unused budget. Separate unrestricted stress cases. Compare Monk controls, matched kits and role-specific legal kits, entry through upgraded equipment, melee, casters, pets and hybrid builds. Hold spend, gear, seed and pace fixed for causal claims.
4. Use paired.py dragon IDs and seeds 11–15, 900 s at level 60 for standard VP trials. Test 800 and 1200 ms as distinct shared input intervals. Respect casts, mana, recovery, cooldowns, silence, stun and movement limits. Trace attempts, paid casts, hits, resists, healing, mana, pet survival, discipline windows, debuff starvation, frontal checks and cause of death. Investigate controller, fixture and measurement errors before tuning gameplay. Expand ambiguous small samples with identical additional --seeds on plan and verify.

## Limits of this public edition

Use the archived plan and trial verifier only. The operator-only harness, mutable fixtures, credentials and current release configuration are excluded. Do not initiate a fresh realm run from these instructions. The public study directory contains the paired verifier and archived inputs. Full audit mode requires the matching game source. Report the exact retest and negative control for any missing evidence.

## Close the cycle

Record the revision, assumptions, plans, seeds, trials, coverage gaps, limits and required owner decisions. Preserve review independence. Never report a simulated outcome as player acceptance.
