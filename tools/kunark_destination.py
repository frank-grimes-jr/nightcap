"""Bind the reviewed class roster to personal progression without enabling an era."""
import csv
import json
from pathlib import Path

import kunark_classes
from personal_era_policy import CONFIG, HEADER, generate, source_hash, validate

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "config/kunark-destination.json"


def expected():
    policy = validate(json.loads(CONFIG.read_bytes()))
    if HEADER.read_text(encoding="utf8") != generate(policy):
        raise ValueError("Stale personal permission header")
    if kunark_classes.HEADER.read_text(encoding="utf8") != kunark_classes.generate():
        raise ValueError("Stale class assignments")
    with kunark_classes.ROSTER.open(encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    counts = {}
    for cls in kunark_classes.CLASSES:
        counts[cls] = {decision: sum(row["class"] == cls and row["decision"] == decision
                                     for row in rows)
                       for decision in ("allow", "continuity", "hold", "defer-shared")}
    return {
        "version": 1, "era": 1, "credential": 9840, "cap": 60,
        "classic_spells": len(policy["spells"]), "existing_aa_ranks": len(policy["aa_ranks"]),
        "added_aa_ranks": [], "next_era": None, "class_decisions": counts,
        "inputs": {str(p.relative_to(ROOT).as_posix()): source_hash(p)
                   for p in [CONFIG, HEADER, kunark_classes.ROSTER, kunark_classes.HEADER,
                             *(ROOT / s["path"] for s in policy["sources"])]}
    }


def verify(candidate):
    if candidate != expected():
        raise ValueError("Kunark destination differs from reviewed class or era inputs")
    policy = json.loads(CONFIG.read_bytes())
    if policy["eras"][1]["credential"] != candidate["credential"]:
        raise ValueError("Credential mismatch")
    if candidate["existing_aa_ranks"] != 2112 or candidate["classic_spells"] != 1308:
        raise ValueError("Compatibility baseline changed")
    return candidate


if __name__ == "__main__":
    verify(json.loads(MANIFEST.read_bytes()))
    print("Kunark destination verified offline. Task 9840 required for personal access.")
