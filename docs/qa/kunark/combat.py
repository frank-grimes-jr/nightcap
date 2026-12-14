"""Private Kunark QA content migration. Supply a separately verified hostname."""
import csv
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
FIELDS = {'items': set('hp mana healamt spelldmg attack shielding focuseffect damage'.split()),
          'npc_types': set('hp mindmg maxdmg hp_regen_rate CR FR'.split())}

def records():
    grouped = defaultdict(dict)
    with (ROOT/'combat.csv').open(encoding='utf8') as src:
        for row in csv.DictReader(src):
            table, field = row['table'], row['field']
            key = table, int(row['id']), row['name']
            if field not in FIELDS[table] or field in grouped[key]:
                raise ValueError(row)
            grouped[key][field] = int(row['before']), int(row['after'])
    return grouped

def migration(undo=False):
    lines = ["DELIMITER //", "BEGIN NOT ATOMIC",
             "DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;",
             "IF NOT (@kunark_qa_host <=> @@hostname) OR NOT EXISTS (SELECT 1 FROM rule_values WHERE ruleset_id=1 AND rule_name='Expansion:CurrentExpansion' AND rule_value='1') THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Wrong private realm'; END IF;",
             "START TRANSACTION;"]
    for (table, key, name), changes in records().items():
        target = ','.join(f'{c}={v[not undo]}' for c,v in changes.items())
        prior = ' AND '.join(f'{c}={v[undo]}' for c,v in changes.items())
        lines.append(f"UPDATE {table} SET {target} WHERE id={key} AND BINARY name=0x{name.encode().hex()} AND {prior};")
        lines.append(f"IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unexpected {table} {key}'; END IF;")
    return '\n'.join(lines+['COMMIT;', 'END//', 'DELIMITER ;', ''])
