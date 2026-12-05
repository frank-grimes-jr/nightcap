"""Build the five custom AA entries and their guarded installer."""
import argparse
import json
from pathlib import Path

from wpm_migration import migration


ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "docs/releases/thj-aa-completion"
CATALOG = ROOT / "config/thj-aa-custom-catalog.json"
ALL_CLASSES = (1 << 17) - 1

# Each string identity is independent from the ability and rank primary keys.
TEXT = {
    50011: ("Consume Item", "Consume", "Item",
            "Feed a matching item on your cursor to the item in your Power Source slot. "
            "A successful feeding consumes one copy. Reuse time is 5 seconds."),
    50012: ("Situational Awareness", "", "",
            "Each rank increases the range at which you can find nearby NPCs through tracking."),
    50013: ("Dimensional Armory", "Dimensional", "Armory",
            "Summon a ring that opens your Magician pet's equipment. Requires level 50. "
            "Reuse time is 1 hour."),
    50014: ("Troubadour's Weapon Mastery", "", "",
            "Increases your physical skill damage by 10 percent."),
    50015: ("Return Bash", "", "",
            "After a riposte, you have a 20, 35 or 50 percent chance by rank to bash. "
            "Each rank also increases your chance to riposte."),
}


def catalog():
    data = {name: [] for name in ("aa_ability", "aa_ranks", "aa_rank_effects", "aa_rank_prereqs")}

    def add(family, sid, classes, rank_ids, costs, *, reuse=0, level=1, effects=()):
        data["aa_ability"].append(dict(
            id=family, name=TEXT[sid][0], category=1 if classes == ALL_CLASSES else -1,
            classes=classes, races=65535, drakkin_heritage=127, deities=131071,
            status=0, type=1 if classes == ALL_CLASSES else 3, charges=0, grant_only=0,
            first_rank_id=rank_ids[0], enabled=1, reset_on_death=0, auto_grant_enabled=0,
        ))
        for index, (rid, cost) in enumerate(zip(rank_ids, costs, strict=True)):
            data["aa_ranks"].append(dict(
                id=rid, upper_hotkey_sid=sid if reuse else -1, lower_hotkey_sid=sid if reuse else -1,
                title_sid=sid, desc_sid=sid, cost=cost, level_req=level,
                spell=8 if reuse else -1, spell_type=0, recast_time=reuse, expansion=0,
                prev_id=rank_ids[index-1] if index else -1,
                next_id=rank_ids[index+1] if index+1 < len(rank_ids) else -1,
            ))
            for slot, (effect, base, limit) in enumerate(effects[index] if effects else (), 1):
                data["aa_rank_effects"].append(dict(rank_id=rid, slot=slot, effect_id=effect,
                                                    base1=base, base2=limit))

    add(17785, 50011, ALL_CLASSES, [17785], [0], reuse=5)
    add(17786, 50012, ALL_CLASSES, list(range(18973, 18978)), [5] * 5)
    add(16001, 50013, 1 << 12, [16001], [0], reuse=3600, level=50)
    add(30203, 50014, 1 << 7, [49980], [0], effects=[[(185, 10, -1)]])
    add(30204, 50015, 1 | (1 << 2), [49981,49982,49983], [3,6,9],
        effects=[[(224, chance, 10), (173, rank, 0)] for rank, chance in enumerate((20,35,50), 1)])
    return data


def install(data):
    groups = []
    for table, rows in data.items():
        if table in ("aa_ability", "aa_ranks"):
            groups.extend(dict(table=table, key={"id": row["id"]}, before=[], after=[row]) for row in rows)
        else:
            # Also guard empty child groups. A stale effect can turn an active AA passive.
            for rank in data["aa_ranks"]:
                key = rank["id"]
                groups.append(dict(table=table, key={"rank_id": key}, before=[],
                                   after=[row for row in rows if row["rank_id"] == key]))
    name = "install_nightcap_thj_aa"
    families = ",".join(str(row["id"]) for row in data["aa_ability"])
    ranks = ",".join(str(row["id"]) for row in data["aa_ranks"])
    guard = f""" IF EXISTS (SELECT 1 FROM aa_ability WHERE first_rank_id IN ({ranks}) AND id NOT IN ({families}))
 OR EXISTS (SELECT 1 FROM aa_ranks WHERE (prev_id IN ({ranks}) OR next_id IN ({ranks})) AND id NOT IN ({ranks}))
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Custom AA rank already referenced by another chain'; END IF;"""
    sql = migration(groups, name).replace(" START TRANSACTION;", " START TRANSACTION;\n" + guard)
    return f"DROP PROCEDURE IF EXISTS {name};\n" + sql


def client_text(raw, text=TEXT):
    expected = {(sid, kind): value.encode("ascii") for sid, values in text.items()
                for kind, value in enumerate(values, 1) if value}
    seen = set()
    for line in raw.splitlines():
        fields = line.split(b"^", 2)
        if len(fields) != 3 or not fields[0].isdigit() or not fields[1].isdigit():
            continue
        key = (int(fields[0]), int(fields[1]))
        if key in expected:
            if key in seen or fields[2].removesuffix(b"^0") != expected[key]:
                raise ValueError(f"AA client string collision at {key}")
            seen.add(key)
    extra = [f"{sid}^{kind}^".encode("ascii") + value + b"\r\n"
             for (sid, kind), value in expected.items() if (sid, kind) not in seen]
    if not extra:
        return raw
    return raw + (b"\r\n" if raw and not raw.endswith(b"\n") else b"") + b"".join(extra)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = catalog()
    outputs = {CATALOG: json.dumps(data, indent=2) + "\n", RELEASE / "custom-forward.sql": install(data)}
    for path, content in outputs.items():
        if args.check:
            if path.read_text(encoding="utf-8") != content:
                raise ValueError(f"Stale generated file {path}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
