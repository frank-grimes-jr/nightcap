"""Build the two unsigned RoF2 assets from the December 4 signed release."""
import argparse
import hashlib
import json
from pathlib import Path

from thj_custom_aa import client_text


BASE = {
    "dbstr_us.txt": "1fd3fb777006213f94ac59037068d1f2ec7ae4d51f8c0f99aec45dfd9425e93b",
    "spells_us.txt": "63067836b4b903dab1804d15bf1a1f73502ddc998a1a8ab9fdd5675b2780498b",
}
# Each description is shared by the ranks in its family. Other string types
# with the same SID include titles and hotkeys and must be retained verbatim.
EXECUTE = ("The extra damage applies to ordinary NPCs at or below your level. "
           "It scales with target health, your level and the power of the effect. "
           "Rare enemies, raid targets and pets are immune to this extra damage.")
DESCRIPTIONS = {
    113: "Increases the chance of scoring a physical critical hit.",
    119: "Grants a chance to finish a fleeing enemy below 10 percent health with a powerful blow. " + EXECUTE,
    644: "Grants a chance to deal extra damage to a qualifying humanoid with a bow. " + EXECUTE,
    735: "Prevents fizzles on spells up to level 54, 56, 58, 62, 64 or 66 by rank.",
    912: "Temporarily increases maximum health and heals you. The exertion costs health over time. "
         "The health bonus, initial heal and periodic cost scale with your level.",
    937: "Increases the chance of scoring a physical critical hit.",
    940: "Increases the chance of scoring a physical critical hit.",
    1021: "Each rank allows one more long-duration buff, up to 25 additional buffs.",
    1486: "Qualifying instant-duration direct healing spells from level 30 through 75 can also apply a "
          "heal over time. The chance is 1, 3, 5, 7 or 9 percent by rank.",
    1604: "Enhances your assassination of qualifying humanoids. " + EXECUTE,
    4915: "Spends 40 percent of maximum mana. Each mana point spent deals 4, 4.4 or 4.8 damage by rank. "
          "Shares Mana Burn reuse and leaves the target immune to this line for ten ticks.",
    6546: "Each rank increases attack power by 4. The first three ranks are free. Later ranks cost AA points.",
    7850: "Grants the Paladin a direct heal. Higher ranks strengthen the heal.",
    14200: "Allows qualifying two-handed or throwing attacks to deal extra damage. " + EXECUTE,
}


def patch_rows(raw, wanted, rewrite):
    lines = raw.splitlines(keepends=True)
    seen = set()
    for index, line in enumerate(lines):
        key = line.partition(b"^")[0]
        if key not in wanted:
            continue
        body = line.rstrip(b"\r\n")
        fields = body.split(b"^")
        updated = rewrite(key, fields)
        if updated is None:
            continue
        if key in seen:
            raise ValueError(f"Duplicate client row {key!r}")
        seen.add(key)
        lines[index] = updated + line[len(body):]
    if seen != wanted:
        raise ValueError(f"Missing client rows {wanted - seen}")
    return b"".join(lines)


def strings(raw):
    def replace(key, fields):
        if fields[1] != b"4":
            return None
        suffix = b"^0" if fields[-1] == b"0" else b""
        return key + b"^4^" + DESCRIPTIONS[int(key)].encode("ascii") + suffix

    return client_text(patch_rows(raw, {str(i).encode() for i in DESCRIPTIONS}, replace))


def spells(raw):
    def replace(key, fields):
        if (len(fields) != 237 or fields[1] != b"Volatile Mana Blaze"
                or fields[16] not in (b"3", b"4") or fields[17] != b"10"):
            raise ValueError(f"Unexpected Volatile Mana Blaze preimage {key!r}")
        fields[16] = b"4"
        return b"^".join(fields)

    return patch_rows(raw, {b"11069", b"11070"}, replace)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dbstr", type=Path, required=True)
    parser.add_argument("--spells", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    outputs = {}
    receipt = {}
    for source, transform in ((args.dbstr, strings), (args.spells, spells)):
        raw = source.read_bytes()
        if hashlib.sha256(raw).hexdigest() != BASE[source.name]:
            raise ValueError(f"Signed source mismatch for {source.name}")
        candidate = transform(raw)
        if transform(candidate) != candidate:
            raise ValueError(f"Non-idempotent transformation of {source.name}")
        outputs[source.name] = candidate
        receipt[source.name] = dict(before_sha256=BASE[source.name], bytes=len(candidate),
                                    after_sha256=hashlib.sha256(candidate).hexdigest())
    args.out.mkdir(parents=True, exist_ok=True)
    for name, candidate in outputs.items():
        target = args.out / name
        if target.exists() and target.read_bytes() != candidate:
            raise ValueError(f"Different candidate already present at {target}")
    for name, candidate in outputs.items():
        (args.out / name).write_bytes(candidate)
    print(json.dumps(dict(signed_baseline=2026120401, unsigned_candidates=receipt), indent=2))


if __name__ == "__main__":
    main()
