"""Verify the retained dungeon source required by the isolated Kunark build."""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIN = "1047e8bbd1435b89937a2b01117b177687287cc524eee31293b84608d40bb042"


def catalog():
    source = (ROOT / "server-mods/code/common/dungeon_catalog.h").read_text(encoding="utf8")
    if hashlib.sha256(source.encode()).hexdigest() == PIN:
        return source
    patch = (ROOT / "docs/releases/quick-buff-20261112/retained-native-overlay.patch").read_text(encoding="utf8")
    first = patch.splitlines(keepends=True)[3:12]
    before = "".join(line[1:] for line in first if line[0] in " -")
    after = "".join(line[1:] for line in first if line[0] in " +")
    if source.count(before) != 1:
        raise ValueError("Retained catalog context changed")
    assembled = source.replace(before, after)
    if hashlib.sha256(assembled.encode()).hexdigest() != PIN:
        raise ValueError("Unexpected dungeon mapping or spawn count")
    return assembled


if __name__ == "__main__":
    import sys
    sys.stdout.buffer.write(catalog().encode())
