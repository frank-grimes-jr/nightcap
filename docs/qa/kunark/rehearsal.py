"""Check the immutable inputs used for the private rehearsal. No server access."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools'))

import kunark_catalog
import kunark_destination
import personal_era_policy as policy


def review():
    kunark_destination.verify(json.loads(kunark_destination.MANIFEST.read_bytes()))
    data = policy.validate(json.loads(policy.CONFIG.read_bytes()))
    policy.check_release(data, 0, 50)
    try:
        policy.check_release(data, 1, 60)
    except ValueError as exc:
        if "Destination era lacks" not in str(exc):
            raise
    else:
        raise ValueError("Global release lock unexpectedly changed")
    kunark_catalog.catalog()
    paths = ["era.json", "config/kunark-destination.json", "tools/kunark_catalog.py",
             "tools/kunark_destination.py", "tools/personal_era_policy.py",
             "docs/releases/quick-buff-20261112/retained-native-overlay.patch",
             "docs/qa/kunark/ladder.py", "docs/qa/kunark/ladder-stock.csv",
             "docs/qa/kunark/vambraces.py", "docs/qa/kunark/continuity-items.csv",
             "docs/qa/kunark/earned_quests.py", "docs/qa/kunark/continuity.py",
             "docs/qa/kunark/ladder-classic.csv", "docs/qa/kunark/saved_peak.py",
             "docs/qa/kunark/progression.py", "docs/qa/kunark/earned.py",
             "docs/qa/kunark/pacing.py", "docs/qa/kunark/preflight.py",
             "docs/qa/kunark/vp_conditions.py", "docs/qa/kunark/combat.py",
             "docs/qa/kunark/combat.csv", "docs/qa/kunark/cold_install.py",
             "docs/qa/kunark/postplay.py",
             "server-mods/sql/2026-12-13-kunark-epics.sql",
             "server-mods/sql/2026-12-13-kunark-qa-gear.sql",
             "server-mods/sql/2026-12-13-kunark-qa-peak.sql"]
    return {path: policy.source_hash(ROOT / path) for path in paths}


if __name__ == "__main__":
    receipt = json.loads(Path(__file__).with_name("rehearsal-inputs.json").read_bytes())
    if receipt["policy_inputs"] != review():
        raise ValueError("Rehearsal inputs changed")
    for path, digest in receipt["sources"].items():
        if policy.source_hash(ROOT / path) != digest:
            raise ValueError(f"Review changed file {path}")
    print("Private rehearsal source pins verified. Global release remains closed.")
