"""Render a guarded Kunark QA transaction. Default is forward rehearsal, never a write."""
import argparse
import csv
import hashlib
import re
from pathlib import Path

MANIFEST = Path(__file__).with_name("continuity-items.csv")
DIGEST = "97bc31104fe03fee61a82a0956e6f8c774feac4e41e3a6135f760eeb48c8bca0"
FIELDS = ("augslot3type", "focuseffect", "focustype", "worneffect", "worntype")


def load():
    data = MANIFEST.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Review the changed item manifest before use")
    return list(csv.DictReader(data.decode().splitlines()))


# Earlier QA copies contained an inactive focus ID.
# The fresh Classic import has no focus on these six rows. Keep each input intact.
UNSET_FOCUS = {base + offset for base in (10913, 11668) for offset in (200000, 400000, 600000)}


def states(row, *, fresh_classic=False):
    old, new = (
        [0] + [int(row[k]) for k in ("oldfocus", "oldft", "oldworn", "oldwt")],
        [int(row[k]) for k in FIELDS],
    )
    if fresh_classic and int(row["id"]) in UNSET_FOCUS:
        if old[1:3] != [2341, 0] or new[1:3] != [2341, 0]:
            raise ValueError("Unexpected focus change on socket-only item")
        old[1] = new[1] = -1
    return old, new


def render(host, reverse=False, commit=False, *, fresh_classic=False):
    if not re.fullmatch("[a-f0-9]{12}", host):
        raise ValueError("Expected the private container hostname")
    rows = load()
    statements = []
    for row in rows:
        old, new = states(row, fresh_classic=fresh_classic)
        if reverse:
            old, new = new, old
        fixed = ["slots", "classes", "augslot3visible", "augslot3unk2", "clickeffect",
                 "proceffect", "augtype", "itemclass"]
        where = [f"{k}={int(row[k])}" for k in fixed]
        where.extend(f"{k}={v}" for k, v in zip(FIELDS, old))
        name = row["name"].encode().hex()
        assignment = ",".join(f"{k}={v}" for k, v in zip(FIELDS, new))
        statements.append(f"""UPDATE items SET {assignment}
 WHERE id={int(row['id'])} AND BINARY name=0x{name} AND {' AND '.join(where)};
 IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected item {int(row["id"])}'; END IF;""")
    ids = ",".join(str(int(row["id"])) for row in rows)
    return f"""DELIMITER //
BEGIN NOT ATOMIC
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 START TRANSACTION;
 IF @@hostname <> '{host}' OR DATABASE() <> 'peq'
 OR (SELECT COUNT(*) FROM login_world_servers)<>1
 OR (SELECT COUNT(*) FROM login_world_servers WHERE long_name='Nightcap Kunark QA')<>1
 OR (SELECT COUNT(*) FROM rule_values WHERE ruleset_id=1 AND rule_name='Expansion:CurrentExpansion' AND rule_value='1')<>1
 OR (SELECT COUNT(*) FROM rule_values WHERE ruleset_id=1 AND rule_name IN ('Character:MaxLevel','Character:MaxExpLevel') AND rule_value='60')<>2
 OR EXISTS(SELECT 1 FROM inventory WHERE item_id IN ({ids}) AND augment_three<>0)
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Isolated Kunark QA and empty target sockets required'; END IF;
 {chr(10).join(statements)}
 {'COMMIT' if commit else 'ROLLBACK'};
END//
DELIMITER ;
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host")
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--fresh-classic", action="store_true")
    parser.add_argument("--commit", action="store_true")
    args = parser.parse_args()
    print(render(args.host, args.reverse, args.commit, fresh_classic=args.fresh_classic))
