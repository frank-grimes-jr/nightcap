"""Audit saved evidence or reconcile a private native run against its frozen plans."""
import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
import unittest


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def audit(root, qa, snapshots):
    loader = unittest.TestLoader()
    suites = unittest.TestSuite()
    extra = {"combat": [], "sustain": []}
    if (root / "artifacts/realm/balance/round8").is_dir():
        extra["paired_private"] = []
    extra.update(snapshots)
    pending = []
    for path in sorted(qa.glob("check_*.py")):
        name = path.stem.removeprefix("check_")
        if name in extra:
            continue
        if "unittest" in path.read_text(encoding="utf-8"):
            suites.addTests(loader.loadTestsFromName(path.stem))
        else:
            pending.append(name)
    if not suites.countTestCases():
        raise ValueError("No regression tests found")
    result = unittest.TextTestRunner().run(suites)
    failed = []
    for name, args in extra.items():
        proc = subprocess.run([sys.executable, "-B", qa / f"check_{name}.py", *args], cwd=root)
        if proc.returncode:
            failed.append(name)
    print("Standalone checks:", sorted(extra), "failed:", failed)
    print("Separate snapshot or raw export steps:", pending)
    return result.wasSuccessful() and not failed and not result.skipped


def reconcile(plans, rows, dragons, seeds):
    expected = {}
    for plan in plans:
        name = plan["plan"]
        costs = [tuple(map(int, token.split("/"))) for token in plan["purchases"].split()]
        spend = sum(cost for rank, cost in costs)
        if not name or name in expected or len(set(rank for rank, cost in costs)) != len(costs):
            raise ValueError(f"Invalid or duplicate plan/rank in {name}")
        if spend > int(plan["budget"]) or any(cost < 0 for rank, cost in costs):
            raise ValueError(f"Invalid spend in {name}")
        if int(plan["pace"]) <= 0 or len(plan["gear"].split()) != 20:
            raise ValueError(f"Check timing and equipment in {name}")
        expected[name] = (plan["classes"], int(plan["pace"]), spend)
    if not expected or not seeds or len(set(seeds)) != len(seeds):
        raise ValueError("Require plans and distinct seeds")
    remaining = set(itertools.product(expected, dragons, seeds))
    outcomes = {"npc_death": "wins", "player_death": "deaths", "timeout": "timeouts"}
    scores = {}
    for row in rows:
        key = row["plan"], row["boss"], int(row["seed"])
        if key not in remaining:
            raise ValueError(f"Duplicate or unexpected trial {key}")
        remaining.remove(key)
        actual = row["classes"], int(row["pace"]), int(row["aa"])
        if actual != expected[key[0]] or row["missing"] or int(row["min_gap"]) < actual[1]:
            raise ValueError(f"Build, action or timing mismatch {key}")
        score = scores.setdefault(key[:2], dict.fromkeys(outcomes.values(), 0))
        score[outcomes[row["outcome"]]] += 1
    return {"plans": len(expected), "trials": len(rows), "remaining": sorted(remaining),
            "scores": [dict(plan=p, dragon=dragons[b], **counts)
                       for (p, b), counts in sorted(scores.items())]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["audit", "plan", "verify"])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--plans", type=Path)
    parser.add_argument("--trials", type=Path)
    parser.add_argument("--seeds", type=int, nargs="+")
    parser.add_argument("--snapshots", type=Path, help="JSON object of check names to ordered paths")
    args = parser.parse_args()
    root = args.root.resolve()
    qa = root / "docs/qa/kunark"
    if not qa.is_dir():
        qa = root / "study"
        if args.mode == "audit":
            parser.error("Full audit requires the matching game source checkout. Use verify for the archived study.")
    if not (qa / "paired.py").is_file() or not __debug__:
        parser.error("Use the Kunark checkout with Python assertions enabled")
    sys.path.insert(0, str(qa))
    import paired
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    if args.mode == "audit":
        realm = root / "artifacts/realm"
        snapshots = {}
        if (realm / "items0.tsv").is_file():
            snapshots = {"equipment": [realm], "original_peak": [realm],
                         "progression": [realm / "current", realm / "progression"],
                         "earned": [realm / "progression", realm / "rewards/installed"],
                         "pacing": [realm / "encounters", realm / "pacing/current"]}
        if args.snapshots:
            snapshots.update(json.loads(args.snapshots.read_text()))
        for name, paths in snapshots.items():
            if name not in {"equipment", "original_peak", "progression", "earned", "pacing"}:
                parser.error(f"Unknown snapshot check {name}")
            if not isinstance(paths, list) or len(paths) != (1 if name in {"equipment", "original_peak"} else 2):
                parser.error(f"Wrong path count for {name}")
        print(root, revision, flush=True)
        return 0 if audit(root, qa, snapshots) else 1
    if not args.plans or (args.mode == "verify") != bool(args.trials):
        parser.error("Supply --plans and include --trials only for verify")
    seeds = args.seeds or list(paired.SEEDS)
    digest = hashlib.sha256(args.plans.read_bytes()).hexdigest()
    report = reconcile(read(args.plans), read(args.trials) if args.trials else [], paired.DRAGONS, seeds)
    report.update(revision=revision, plans_sha256=digest, seeds=seeds)
    print(json.dumps(report, indent=2))
    return 1 if args.mode == "verify" and report["remaining"] else 0


if __name__ == "__main__":
    sys.exit(main())
