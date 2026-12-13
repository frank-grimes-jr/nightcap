"""Check the native epic diagnostic evidence directory, including pre-fix controls."""
import json
import sys
from pathlib import Path


def check_resurrection(root):
    for phase in ("before", "after"):
        for slot in range(3):
            for tier in range(2):
                for state in ("clean", "dirty", "reload", "spent", "expired"):
                    path = root / f"{phase}-{slot}-{tier}-{state}"
                    case = json.loads(path.with_suffix(".in").read_bytes())
                    assert case["builds"][0]["classes"][slot] == 2, path
                    probe = json.loads(path.with_suffix(".json").read_bytes())["pet_probe"]
                    action, = probe["actions"]
                    assert action["id"] == 5532 + 800000 * tier, path
                    assert action["permitted"] and action["started"] and action["corpse"], path
                    lines = path.with_suffix(".log").read_text().splitlines()
                    invalid = phase == "before" and state == "dirty"
                    assert f"corpse NPC flag {int(invalid)}" in lines, path
                    if state in ("reload", "spent", "expired"):
                        assert f"restored {int(state != 'expired')} {int(state == 'spent')}" in lines, path
                    requests = [line for line in lines if line.startswith("Rez to world")]
                    xp = 0 if state == "spent" else 10000
                    expected = [] if invalid or state == "expired" else [f"Rez to world Fixture 1524 {xp} 928001"]
                    assert requests == expected, (path, requests)
                    assert not any("denied" in line.lower() for line in lines), path


def check_journals(root):
    for profession in range(1, 17):
        count = 2 if profession in (4, 15) else 1
        for step in range(count + 2):
            path = root / f"grant-{profession}-{step}.json"
            state = json.loads(path.read_bytes())["journal"]
            assert state["completed"] == (step >= count), path
            assert state["active"] == (step < count), path
            assert state["history"] == (step > count), path
            assert state["loaded"] == (0 < step <= count), path
            if count == 2 and step < count:
                assert state["first"] + state["second"] == 2 - step, path
        if count == 2:
            pair = json.loads((root / f"pair{profession}.json").read_bytes())
            assert pair["cursor"] == 2 and pair["journal"]["completed"], profession


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled")
    evidence = Path(sys.argv[1])
    check_resurrection(evidence)
    check_journals(evidence)
    print("Verified 60 resurrection controls, 16 journal histories and both paired deliveries.")
