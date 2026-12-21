"""Bounded, read-only Nightcap source routing and reviewed-file drift checks."""
import argparse
import hashlib
import json
from pathlib import Path


def file_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def inspect(manifest, topic=None, root=None, check=False):
    topics = manifest["topics"]
    if topic and topic not in topics:
        raise ValueError("Unknown topic: " + topic)
    selected = [topic] if topic else list(topics)
    output = {"audited_at": manifest["audited_at"],
              "scope": "Reviewed local files; not runtime or player QA evidence",
              "topics": {}}
    drift = False
    for name in selected:
        result = []
        for entry in topics[name]:
            base = Path(root if root is not None else entry["root"]).resolve()
            relative = Path(entry["path"])
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError("Manifest paths must stay inside their source root")
            path = (base / relative).resolve()
            if not path.is_relative_to(base):
                raise ValueError("Resolved source escapes its source root")
            row = {"path": str(path), "role": entry["role"]}
            if check:
                try:
                    row["state"] = ("unchanged" if file_hash(path) == entry["sha256"]
                                    else "changed: review implementation and evidence")
                except FileNotFoundError:
                    row["state"] = "missing: select the correct checkout"
                except OSError as error:
                    row["state"] = "unavailable: " + type(error).__name__
                drift |= row["state"] != "unchanged"
            result.append(row)
        output["topics"][name] = result
    return output, drift


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topic", help="operations, multiclass, items, world, client, admin, balance")
    parser.add_argument("--root", type=Path, help="Check paths in a selected checkout instead of audit locations")
    parser.add_argument("--check", action="store_true", help="Hash reviewed files; returns 1 on change/missing source")
    parser.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parents[1] / "references/sources.json")
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        result, drift = inspect(manifest, args.topic, args.root, args.check)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    return 1 if drift else 0


if __name__ == "__main__":
    raise SystemExit(main())
