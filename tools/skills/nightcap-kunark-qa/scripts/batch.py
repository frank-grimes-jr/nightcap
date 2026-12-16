"""Schedule a frozen private matrix. The caller owns realm isolation and fixture cleanup."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import tempfile


def execute(matrix, cases, directory, fingerprint, fight, workers=7):
    """fight(plan, boss_id, seed, empty_directory) returns one parsed trial dict."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    jobs = matrix["remaining"]
    names = {name for name, boss, seed in jobs}
    if matrix["trials"] or names != set(cases) or not jobs:
        raise ValueError("Use the full plan matrix and matching private cases")
    if not re.fullmatch("[0-9a-f]{64}", fingerprint):
        raise ValueError("Supply a SHA-256 of probe, controller, flags, catalog and fixture inputs")
    stamp = json.dumps([matrix, cases, fingerprint], sort_keys=True).encode()
    run = directory / hashlib.sha256(stamp).hexdigest()
    run.mkdir(exist_ok=True)
    groups = defaultdict(list)
    for name, boss, seed in jobs:
        builds = cases[name]["builds"]
        if len(builds) != 1 or int(builds[0]["test_character_id"]) <= 0:
            raise ValueError(f"Expected one scratch character for {name}")
        groups[int(builds[0]["test_character_id"])].append((name, boss, seed))

    def process(group):
        results = []
        for key in group:
            name, boss, seed = key
            dest = run / hashlib.sha256(json.dumps(key).encode()).hexdigest()[:24]
            if not dest.exists():
                stage = Path(tempfile.mkdtemp(dir=run))
                row = fight(name, int(boss), seed, stage)
                validate(row, key)
                (stage / "trial.json").write_text(json.dumps(row), encoding="utf-8")
                stage.rename(dest)
            row = json.loads((dest / "trial.json").read_text(encoding="utf-8"))
            validate(row, key)
            results.append(row)
        return results

    # One controller owns a scratch realm. Leave a stale lock for recovery after a crash.
    lock = directory / "active.lock"
    lock.touch(exist_ok=False)
    try:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            return [row for group in pool.map(process, groups.values()) for row in group]
    finally:
        lock.unlink()


def validate(row, key):
    if (row["plan"], str(row["boss"]), int(row["seed"])) != key:
        raise ValueError(f"Wrong trial returned for {key}")
    if row["outcome"] not in {"npc_death", "player_death", "timeout"}:
        raise ValueError(f"Invalid outcome for {key}")
    if row["missing"] or int(row["min_gap"]) < int(row["pace"]):
        raise ValueError(f"Missing actions or impossible input timing for {key}")
