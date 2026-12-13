"""Verify the private two-client epic response matrix against native and SQL traces."""
from itertools import product
import json
from pathlib import Path
import sys


def verify(root):
    summaries = (root / "replies.log").read_text().splitlines()
    for slot, tier, loaded, accept in product(range(3), range(2), range(2), range(2)):
        key = f"response-{slot}-{tier}-{loaded}-{accept}"
        path = root / "evidence" / key
        data = json.loads(path.with_suffix(".in").read_bytes())
        action, = data["pet_probe"]["actions"]
        assert data["builds"][0]["classes"][slot] == 2 and data["recipient"] == 55, key
        assert action["reload"] == bool(loaded) and action["answer"] == accept, key
        assert action["id"] == 5532 + tier * 800000, key
        lines = path.with_suffix(".log").read_text().splitlines()
        assert lines.count("Offer 1 pending 1 spell 1524 zone 102 x -772 base 299182600") == 1, key
        moves = [line for line in lines if line.startswith("Destination ")]
        assert moves == ["Destination 102 -772 -91 9.75"] * accept, key
        for attempt in (0, 1):
            prefix = f"Reply {attempt} pending 0 complete {accept} rezzed {accept} delta {9600 * accept} "
            assert sum(line.startswith(prefix) for line in lines) == 1, key
        db = f"{key} {key} ok {accept}\t{10000 * (1 - accept)}\t1"
        assert summaries.count(db) == 1, key
    print("Verified 12 acceptances, 12 declines and 24 repeated responses")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
