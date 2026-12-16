"""Emit aggregate SELECT checks for a closed Classic source database."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
SQL = ROOT / "server-mods/sql"


def read(name):
    return (SQL / ("2026-12-13-kunark-" + name + ".sql")).read_text(encoding="utf8")


def queries():
    yield "START TRANSACTION READ ONLY"
    guards = read("epics").split(" UPDATE spawn2 SET")[0]
    checks = re.findall(r"\n IF (.*?)\s+THEN\s+SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='([^']+)'", guards, re.S)
    if len(checks) != 5:
        raise ValueError("Review epic guards")
    for condition, label in checks:
        if ";" in condition or not re.fullmatch(r"[a-zA-Z0-9 ]+", label):
            raise ValueError("Unexpected SQL fragment")
        yield f"SELECT '{label}' AS blocker, IF(({condition}), 1, 0) AS blocked"
    yield """SELECT 'Epic era drift', COUNT(*)<>2 FROM spawn2
        WHERE version=0 AND max_expansion=-1 AND _condition=0 AND
        (id,spawngroupid,zone,min_expansion) IN ((6015,362,'cauldron',7),(674,3908,'permafrost',3))"""
    for file, count in (("qa-gear", 124), ("qa-peak", 56)):
        tuples = read(file).split('INSERT INTO gear VALUES')[1].split(';')[0]
        rows = re.findall(r'\((\d+),\d+,\d+,([01])\)', tuples)
        targets = {int(i) + delta: int(chest) for i, chest in rows
                   for delta in (0, 200000, 400000, 600000)}
        if len(targets) != count:
            raise ValueError(file)
        ids = ','.join(map(str, targets))
        chests = ','.join(str(i) for i in targets if targets[i])
        yield f"""SELECT '{file}', COUNT(*)<>{count} FROM items WHERE id IN ({ids})
        AND focuseffect=-1 AND worneffect=-1 AND focustype=0 AND worntype=0
        AND (id NOT IN ({chests}) OR (slots=131072 AND augslot3type=0 AND augslot3visible=1
        AND 22 NOT IN (augslot1type,augslot2type,augslot4type,augslot5type,augslot6type)))"""
    yield """SELECT 'VP conditions', COUNT(*)<>2 FROM spawn_conditions WHERE zone='veeshan'
        AND ((id=1 AND value=0 AND name='VeeshanOld') OR (id=2 AND value=1 AND name='VeeshanNew'))"""
    yield """SELECT 'VP state', EXISTS(SELECT 1 FROM spawn_condition_values WHERE zone='veeshan')
        OR EXISTS(SELECT 1 FROM zone_state_spawns WHERE zone_id=108)
        OR EXISTS(SELECT 1 FROM spawn_events WHERE zone='veeshan')"""
    yield "SELECT 'Trophy IDs', COUNT(*)<>0 FROM items WHERE id BETWEEN 963220 AND 963228"
    yield "ROLLBACK"


if __name__ == "__main__":
    print(";\n".join(queries()) + ";")
