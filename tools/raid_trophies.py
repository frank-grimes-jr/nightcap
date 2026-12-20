"""Produce a stopped-stack MariaDB migration and the player-facing quality table."""
import argparse
import json
from pathlib import Path
import re

from classic_raid_augments import definitions, literal

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "config/raid-trophy-tiers.json"
TIERS = ("Original", "Polished", "Exalted", "Ascended")
STEP = 32
FRIENDLY = {"hp", "mana", "healamt", "spelldmg"}
STATS = FRIENDLY | {"ac", "attack", "accuracy", "avoidance", "endur", "mr", "pr", "cr",
                    "fr", "dr", "heroic_sta", "heroic_dex", "heroic_int", "heroic_str", "heroic_wis"}
LABELS = {"hp": "HP", "mana": "mana", "ac": "AC", "attack": "ATK", "healamt": "healing",
          "spelldmg": "spell damage", "endur": "endurance", "mr": "magic resist",
          "fr": "fire resist", "cr": "cold resist", "pr": "poison resist", "dr": "disease resist"}


def baseline():
    """Reconstruct the contemporary preimage, including December's four-field rounding."""
    rows, _ = definitions()
    for row in rows:
        for key in FRIENDLY:
            row[key] = ((row[key] + 4) // 5) * 5
    sql = (ROOT / "server-mods/sql/2026-12-13-kunark-qa-gear.sql").read_text(encoding="utf-8")
    values = sql.split("INSERT INTO trophies VALUES")[1].split(";")[0]
    for idx, name, stats in re.findall(r"\((\d+),\d+,\d+,'([^,]+)',([0-9,]+)\)", values):
        i = int(idx)
        name = name.replace("''", "'")
        row = dict(rows[3], id=963220 + i, Name=name, lore=name, icon=946 + i, mr=0,
                   reqlevel=55 if i < 3 else 60, reclevel=55 if i < 3 else 60)
        row.update(zip(("hp", "mana", "ac", "attack", "healamt", "spelldmg"), map(int, stats.split(",")), strict=True))
        rows.append(row)
    if [r["id"] for r in rows] != [*range(963200, 963216), *range(963220, 963229)]:
        raise ValueError("Unknown trophy baseline")
    return [{**dict.fromkeys(sorted(STATS), 0), **row} for row in rows]


def catalog():
    items = json.loads(CATALOG.read_bytes())
    for item, old in zip(items, baseline(), strict=True):
        stats = item["stats"]
        if (item["id"], item["name"]) != (old["id"], old["Name"]) or not {"hp", "mana"} <= stats.keys():
            raise ValueError(item)
        for stat, steps in stats.items():
            if (stat not in STATS or len(steps) != 4 or not all(type(v) is int and v > 0 for v in steps)
                    or steps != sorted(set(steps)) or (stat in FRIENDLY and any(v % 5 for v in steps))):
                raise ValueError((item["name"], stat, steps))
        if any(old[k] > stats.get(k, [0])[0] for k in STATS):
            raise ValueError("Existing stat lost on " + item["name"])
    return items


def upgraded():
    for item, old in zip(catalog(), baseline(), strict=True):
        for tier, quality in enumerate(TIERS):
            row = dict(old, id=old["id"] + STEP * tier)
            if tier:
                row["Name"] += f" ({quality})"
            row.update({key: steps[tier] for key, steps in item["stats"].items()})
            yield row


def insert(table, rows):
    columns = ",".join(f"`{k}`" for k in rows[0])
    values = ",\n".join("(" + ",".join(literal(r[k]) for k in rows[0]) + ")" for r in rows)
    return f"INSERT INTO {table} ({columns}) VALUES\n{values};"


def migration():
    before = baseline()
    after = list(upgraded())
    assignments = ",".join(f"i.`{k}`=t.`{k}`" for k in sorted(STATS))
    return f"""-- MariaDB 10.11. Stop the game and back up before applying. See docs/items/raid-trophies/.
DELIMITER //
BEGIN NOT ATOMIC
  DECLARE present INT;
  DECLARE started BOOL DEFAULT FALSE;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    IF started THEN ROLLBACK; END IF;
    DROP TEMPORARY TABLE IF EXISTS trophy_before, trophy_after;
    RESIGNAL;
  END;
  IF @@in_transaction OR NOT @@autocommit OR @@group_concat_max_len < 65536
     OR NOT EXISTS(SELECT 1 FROM information_schema.tables
       WHERE table_schema=DATABASE() AND table_name='items' AND engine='InnoDB')
     OR EXISTS(SELECT 1 FROM information_schema.triggers
       WHERE trigger_schema=DATABASE() AND event_object_table='items') THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Check transaction, group_concat_max_len, engine and item triggers';
  END IF;
  CREATE TEMPORARY TABLE trophy_before LIKE items;
  CREATE TEMPORARY TABLE trophy_after LIKE items;
  {insert('trophy_before', before)}
  {insert('trophy_after', after)}
  SELECT GROUP_CONCAT(CONCAT('BINARY i.`',COLUMN_NAME,'` <=> BINARY t.`',COLUMN_NAME,'`')
         ORDER BY ORDINAL_POSITION SEPARATOR ' AND ') INTO @trophy_compare
    FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='items'
      AND COLUMN_NAME NOT IN ('created','updated','verified');
  SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
  START TRANSACTION;
  SET started=TRUE;
  SELECT COUNT(*) INTO present FROM items i JOIN trophy_after t ON t.id=i.id FOR UPDATE;
  IF present=25 THEN
    SET @trophy_sql=CONCAT('SELECT COUNT(*) INTO @matches FROM items i JOIN trophy_before t ON t.id=i.id WHERE ',@trophy_compare);
    EXECUTE IMMEDIATE @trophy_sql;
    IF @matches<>25 THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Trophy baseline drift';
    END IF;
    UPDATE items i JOIN trophy_after t ON t.id=i.id SET {assignments};
    INSERT INTO items SELECT * FROM trophy_after WHERE id>=963232;
  ELSEIF present<>100 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Missing trophy or occupied tier ID';
  END IF;
  SET @trophy_sql=CONCAT('SELECT COUNT(*) INTO @matches FROM items i JOIN trophy_after t ON t.id=i.id WHERE ',@trophy_compare);
  EXECUTE IMMEDIATE @trophy_sql;
  IF @matches<>100 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Trophy afterimage drift';
  END IF;
  DROP TEMPORARY TABLE trophy_before, trophy_after;
  COMMIT;
END//
DELIMITER ;
"""


def label(key):
    return LABELS.get(key, key.replace("heroic_", "Heroic ").upper() if key.startswith("heroic_") else key)


def table():
    lines = ["# Chest trophy qualities", "", "Each row lists the stats in the order shown. "
             "The three planar effects keep their original strength and shared reuse.", ""]
    for item in catalog():
        if item["id"] in (963200, 963220, 963223):
            lines += [f"## Level {50 if item['id']==963200 else 55 if item['id']==963220 else 60}", "",
                      "| Trophy | Stats | Original | Polished | Exalted | Ascended |",
                      "|---|---|---|---|---|---|"]
        stats = item["stats"]
        cells = [item["name"], ", ".join(map(label, stats))]
        cells += [" / ".join(str(v[i]) for v in stats.values()) for i in range(4)]
        lines.append("| " + " | ".join(cells) + " |")
        if item["id"] in (963215, 963222):
            lines.append("")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sql", type=Path, help="write a new SQL file without connecting to a database")
    parser.add_argument("--table", action="store_true", help="refresh the review table")
    args = parser.parse_args()
    if args.sql:
        with args.sql.open("x", encoding="utf-8") as stream:
            stream.write(migration())
    path = ROOT / "docs/items/raid-trophies/stats.md"
    if args.table:
        path.parent.mkdir(exist_ok=True)
        path.write_text(table(), encoding="utf-8")
    elif not args.sql and path.read_text(encoding="utf-8") != table():
        raise SystemExit("Stale trophy table")
