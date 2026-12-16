---
name: nightcap-kunark-qa
description: Continue Nightcap private Kunark testing, investigate and fix confirmed regressions, run six-dragon Veeshan's Peak (VP) trials, audit progression, gear, legal AAs and combat timing, or resume interrupted QA. Use on requests like "continue Kunark", "tackle the next five", or "retest the dragons".
---

# Continue Kunark QA

Own the whole requested cycle. A status or evidence-only request ends after inspection. For continued testing, take all compatible outstanding leads together, choose the next experiments yourself, fix confirmed issues within scope and retest. Do not stop at a list of recommendations. Carry new actionable findings into the next pass until the requested questions are answered, reproducible evidence supports a hold, or further work requires unavailable access or genuine owner judgment.

## Run the agent team

For a full investigation, the main agent takes the kunark_director role by reading profiles/kunark_director.toml. If already delegated as that director, coordinate directly. Never spawn a second director. A status request only needs inspection.

The owner requests parallel specialist work. Start the relevant named subagents with a shared brief containing the checkout, HEAD, dirty inputs, latest study paths, question, protected scope and requested evidence. Use kunark_equipment for gear, kunark_aa for legal spend, kunark_combat for rotations and kunark_encounters for boss outcomes. Use all four on full cycles. Respect the available thread limit. Queue remaining roles in waves. If a named type has not loaded, use a default subagent with the corresponding profiles/*.toml instructions and the same read-only limits. If capacity is exhausted, perform pending checks sequentially and disclose any loss of independence.

Only the director may edit or operate the private realm. If delegated, the parent retains oversight and explicitly transfers exclusive ownership before any service or fixture work. Check external activity before setup. The batch lock only covers the batch. Keep ownership through restoration. Analysts receive frozen evidence and never touch the realm. On a revision or input change, repeat affected work against a single consistent snapshot.

After results and cleanup, give kunark_auditor a fresh context with the raw evidence and acceptance criteria. Collect its independent counts before sharing the conclusions for comparison. Resolve failures, repeat affected trials and resubmit. Include outstanding UNVERIFIED claims in the report. Preserve evidence-only, native, connected and deployment boundaries. Do not ask the owner to arbitrate ordinary analyst disagreements.

## Reconstruct current state

Use nightcap-development, its operations reference and checkout AGENTS.md. Locate the newest relevant checkout with git worktree list, starting at E:/EQ_Local_Dev/_worktrees/kunark-catalog-20261212. Inspect HEAD, dirty files, docs/qa/kunark/README.md, latest linked studies, current user direction, active scratch processes and newest artifacts/realm/balance/round* files. Prefer current evidence over round numbers. Resolve already-tested leads before scheduling. If a worker owns the scratch pair, continue offline, coordinate through its receipts and wait for safe access. Never reset another run.

Run from that checkout. Let $runner point to this skill's scripts/run.py. Use Python -B with assertions enabled.

~~~powershell
python -B $runner audit
$qa = 'docs/qa/kunark'
python -B $runner plan --plans "$qa/step-plans.csv" > matrix.json
python -B $runner verify --plans "$qa/step-plans.csv" --trials "$qa/step-trials.csv" > score.json
~~~

Use PowerShell 7 and redirect to a unique private run directory. Substitute the current study for step (reference fixture). Check exit codes. Audit runs unittest suites plus standalone checks and available private snapshots. Inspect reported omissions. For relocated exports pass --snapshots with a JSON map of ordered absolute directories. equipment and original_peak take the initial realm export, progression takes current then progression, earned takes progression then rewards/installed, pacing takes encounters then pacing/current. combined and raid_trials consume specific raw worker layouts and can write files. Run those exporters only in matching isolated copies when reproducing those historical studies. Never label saved checks as new combat.

## Design and investigate

1. Record each hypothesis, single varied input, matched control, expected measurement and stopping criterion in the private run ledger. Start from the most recent unresolved items. After step these included intermediate Exalted slots, Xygoz opener versus rescue threshold, Nexona fire resist at fixed HP/AC, Shaman slow with/without Malo and broader tank/utility foundations. Supersede with later findings.
2. Audit original VP, access, raid prerequisites, quests and rewards in documented order (original-peak, progression, earned, pacing, combat, sustain and subsequent studies). Check stock version-zero routes, positive drops, NPC/door state, lockouts, recipes, epic hand-ins and spell/class permissions where implicated. Use tools/tests/test_kunark_*.py and matching Perl/Lua/native checks for changed systems. Preserve Classic controls, custom content, boss difficulty and disabled global Kunark. Confine era fixtures to isolated scratch. Never grant shared access or promote from these results.
3. Freeze step-plans.csv-compatible inputs. Validate race, all held classes, level, slot, LORE, augments, tier and obtainable pre-VP sources against actual exports. Check AA ownership, expansion, ranks, prerequisites, conflicts and costs against the curated catalog. Report actual spend and unused budget. Separate unrestricted stress cases. Compare Monk controls, matched kits and role-specific legal kits, entry through upgraded equipment, melee, casters, pets and hybrid builds. Hold spend, gear, seed and pace fixed for causal claims.
4. Use paired.py dragon IDs and seeds 11–15, 900 s at level 60 for standard VP trials. Test 800 and 1200 ms as distinct shared input intervals. Respect casts, mana, recovery, cooldowns, silence, stun and movement limits. Trace attempts, paid casts, hits, resists, healing, mana, pet survival, discipline windows, debuff starvation, frontal checks and cause of death. Investigate controller, fixture and measurement errors before tuning gameplay. Expand ambiguous small samples with identical additional --seeds on plan and verify.

## Reproduce the step study

Use scripts/native.py for the paired round 19 format. Run this preflight from the checkout with the matrix saved above, using the actual private path for matrix.json.

~~~powershell
python -B (Join-Path (Split-Path $runner) native.py) artifacts/realm/balance/round19 "$qa/step-plans.csv" matrix.json
~~~

It checks both case and flag sets against the plans without connecting to a database. For fresh execution, complete isolation and backups below first. Stage native.py and batch.py together, step19 and repeat19 case and flags JSON, read19.py, plans and matrix inside the disposable worker. Verify finalprobe and slowprobe against step.md in run order. Generate fixtures.json from audited scratch IDs (character_ids integer array) and state_sha256 over the frozen database, cache, configuration and fixture exports. From /tmp/nightcap-balance-peak1214 run:

~~~sh
python3 -B native.py round19 step-plans.csv matrix.json --execute --fixtures fixtures.json > trials.csv
~~~

Execution clears timers for the named scratch characters before each fight. Use only the owned measurement pair. The outer controller owns backup and restoration. Capture stderr and require success before consuming CSV. Retry the same invocation after a recoverable failure. Verify the resulting trials on the host. Later probe contracts require adapting configuration and the parser to their matching study, then rerunning preflight and matched controls.

## Execute private native work

- Read the latest study's probe patch and local driver, parser and flags. Round 19 examples are artifacts/realm/balance/round19/{step19,repeat19,read19}.py. They depend on earlier harnesses. Verify actual source, build, database host, isolated network, mounts, scratch fixture ownership, free space and baseline hashes before writes. Distinguish the private login realm from the disposable measurement pair. Record initial services, expansion, both caps, item cache, affected tables and rollback copies. Use fresh isolated copies if pins drift. Keep credentials and raw traces private.
- Prepare the matching tests:balance probe and one case per plan. Reuse reviewed per-fight logic in a run-local adapter. Avoid importing old top-level scripts with side effects. Pass the JSON plan report, private cases keyed by plan, one lock directory per scratch realm, input SHA-256 and fight callback to scripts/batch.py execute. Hash probe binary, driver/parser, flags, frozen exports, fixture state and dirty sources together. Use the same inputs to resume. Confirm no worker or child remains before clearing a stale lock.
- For fight(plan, boss_id, seed, stage), copy the case, set encounter NPC and pool position, apply the reviewed boss and rotation flags and NIGHTCAP_BALANCE_RNG_SEED. Reset only the owned fixture's timers in the verified scratch DB. Run the paired probe with tests:balance and unique input/output paths in stage, capture log, check exit and timeout, parse one complete step-trials-compatible row from raw output. Keep raw files there. Use serial execution per character. Smoke-test one matched control before the batch. If the active driver already provides equivalent isolation and recovery, use it directly.
- Write returned rows as CSV and verify against the frozen plans. A nonempty remaining list means rerun missing keys. Quarantine corrupt results and diagnose mismatches before retrying. Recompute summary via roles.summarize and add a study-specific check like check_step.py for legal sources, exact unchanged control fields, actions and known regressions. Compare wins, deaths, timeouts, duration and resource use per plan and dragon. Reproduce confirmed defects, fix the narrowest cause, rebuild affected components and repeat all six including controls. Preserve negative findings. Avoid pooled win-rate claims.
- In finally, remove only owned fixtures, restore changed scratch data/cache, check baseline hashes, caps and era, stop only workers started here and record cleanup evidence even on failure. Preserve resumable artifacts. Recheck private login and client pairing when affected. Connected play and owner acceptance require their own evidence.

## Close the cycle

Record source revision and dirty inputs, probe hashes, plans, seeds, trials, summary, checks, negative results, unresolved questions and restore receipts. Update study index, CHANGES, status, installed reference/fingerprints and wiki impact per AGENTS.md. Keep private evidence out of public releases. Report measured changes, coverage gaps and next decision briefly. Resolve routine choices, retries, reversible fixes and follow-ups independently. Ask once with evidence and a recommendation only for an unavoidable difficult tradeoff or required authority, such as changing protected balance constraints, destructive recovery or live promotion. Continue independent work while blocked.
