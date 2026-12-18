"""Stage just the two optional map text files for client release packaging."""
import argparse
from pathlib import Path

OLD = b"P -264.4703, 175.5730, -299.8729,"
NEW = b"P -567.0000, -803.0000, -670.0000,"


def stage(source, dest):
    revisions = {}
    for theme in ("Nightcap", "Nightcap Dark"):
        path = Path(theme) / "hole_1.txt"
        data = (source / path).read_bytes()
        markers = [line for line in data.splitlines() if b"Keeper_of_the_Tombs" in line]
        if len(markers) != 1 or not markers[0].startswith(OLD) or data.count(OLD) != 1:
            raise ValueError("Review map predecessor for " + theme)
        revisions[path] = data.replace(OLD, NEW)
    dest.mkdir(parents=True, exist_ok=False)
    for relative, data in revisions.items():
        (dest / relative).parent.mkdir()
        (dest / relative).write_bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    stage(args.source, args.output)
