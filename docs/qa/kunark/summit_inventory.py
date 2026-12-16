"""Offline candidate inventory. Never grants release authority or writes server data."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
INPUTS = [
    "era.json", "config/personal-era-policy.json", "tools/personal_era_policy.py",
    "server-mods/code/common/personal_era_policy.h",
    "server-mods/sql/2026-12-13-kunark-epics.sql",
    "server-mods/sql/2026-12-13-kunark-qa-gear.sql",
    "server-mods/sql/2026-12-13-kunark-qa-peak.sql",
    *["docs/qa/kunark/" + name + ".py" for name in
      ("earned", "progression", "pacing", "ladder", "vambraces")],
]


def inventory():
    policy = json.loads((ROOT / INPUTS[1]).read_bytes())
    paths = INPUTS + [item["path"] for item in policy["sources"]]
    hashes = {path: hashlib.sha256((ROOT / path).read_text(encoding="utf8").encode()).hexdigest()
              for path in paths}
    results = {}
    for era, cap in [(0, 50), (1, 60)]:
        result = subprocess.run([sys.executable, "-B", INPUTS[2], "--check",
                                 "--era", str(era), "--max-level", str(cap)],
                                cwd=ROOT, capture_output=True, text=True)
        results[str(era)] = result.returncode
        if result.returncode and (era == 0 or "Destination era lacks" not in result.stderr + result.stdout):
            raise RuntimeError(f"Unexpected policy failure for era {era}")
    return {"scope": "private QA inputs only", "unlock_task": policy["unlock_task"],
            "policy_exit": results, "sha256_lf": hashes}


if __name__ == "__main__":
    print(json.dumps(inventory(), indent=2, sort_keys=True))
