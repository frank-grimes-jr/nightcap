"""Generate guarded cultural recipe SQL from an offline, full-row capture.

SQL changes only approved pure-success entry item IDs. No database connection.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
from cultural_armor import plan

TABLES = {'recipe':'tradeskill_recipe', 'entry':'tradeskill_recipe_entries', 'item':'items'}


def migration(snapshot, catalog, rollback=False):
    changes = {row['entry_id']: row for row in plan(snapshot, catalog)}
    if not changes:
        raise ValueError('No pending changes; capture the original state for inverse generation')
    if snapshot['consumer']:
        raise ValueError('Output is used as a crafting ingredient')
    item_ids = {row[key] for row in catalog for key in ('base_item_id', 'ascended_item_id')}
    for task in snapshot['task']:
        tokens = re.findall(r'\d+', (task['item_id_list'] or '')+' '+(task['item_list'] or ''))
        if any(int(token) in item_ids for token in tokens):
            raise ValueError('Output is required by a task; preserve its credit before migration')
    expected_recipes = {row['recipe_id'] for row in catalog}
    if ({row['id'] for row in snapshot['recipe']} != expected_recipes
            or {row['id'] for row in snapshot['item']} != item_ids
            or any(row['recipe_id'] not in expected_recipes for row in snapshot['entry'])):
        raise ValueError('Capture scope does not match the catalog')
    prechecks, postchecks, setup = [], [], []
    for key, table in TABLES.items():
        columns = snapshot['columns'][key]
        if (not columns or len(set(columns)) != len(columns)
                or any(not re.fullmatch('[A-Za-z_][A-Za-z0-9_]*', c) for c in columns)
                or 'id' not in columns):
            raise ValueError('Invalid complete schema')
        guard = 'SHA2(JSON_ARRAY('+','.join('t.`'+c+'`' for c in columns)+'),256)'
        name = 'nc_cultural_'+key
        setup.append(f'CREATE TEMPORARY TABLE {name} (id INT PRIMARY KEY, before_hash CHAR(64), after_hash CHAR(64), old_id INT, new_id INT) ENGINE=InnoDB;')
        values=[]
        for row in snapshot[key]:
            if set(row) != set(columns) | {'before_hash','after_hash'}:
                raise ValueError('Capture must include every column and no unreviewed metadata')
            before, after = row['before_hash'], row['after_hash']
            if any(not re.fullmatch('[0-9a-f]{64}', h) for h in (before, after)):
                raise ValueError('Invalid full-row fingerprint')
            change = changes.get(row['id']) if key == 'entry' else None
            old, new = (change['old'], change['new']) if change else (0, 0)
            if not change and before != after:
                raise ValueError('Unowned row changed in capture')
            if rollback:
                before,after,old,new = after,before,new,old
            values.append(f"({row['id']},'{before}','{after}',{old},{new})")
        for start in range(0,len(values),400):
            setup.append(f'INSERT INTO {name} VALUES '+','.join(values[start:start+400])+';')
        schema_names = ','.join("'"+c+"'" for c in columns)
        prechecks.append(f"IF (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='{table}') <> {len(columns)} OR (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='{table}' AND COLUMN_NAME IN ({schema_names})) <> {len(columns)} THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Cultural schema drift: {key}'; END IF;")
        for checks, field in ((prechecks,'before_hash'),(postchecks,'after_hash')):
            checks.append(f"IF (SELECT COUNT(*) FROM {table} t JOIN {name} g ON t.id=g.id WHERE {guard}=g.{field}) <> {len(values)} THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Cultural row drift: {key} {field}'; END IF;")
    ids=','.join(str(i) for i in sorted(item_ids))
    prechecks += [
        "IF (SELECT COUNT(*) FROM tradeskill_recipe_entries WHERE recipe_id IN (SELECT id FROM nc_cultural_recipe)) <> (SELECT COUNT(*) FROM nc_cultural_entry) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Cultural recipe membership drift'; END IF;",
        f"IF EXISTS (SELECT 1 FROM tradeskill_recipe_entries WHERE componentcount>0 AND item_id IN ({ids})) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Cultural armor became a component'; END IF;",
        "IF EXISTS (SELECT 1 FROM task_activities WHERE CONCAT(COALESCE(item_id_list,''),' ',COALESCE(item_list,'')) REGEXP '(^|[^0-9])("+'|'.join(str(i) for i in sorted(item_ids))+")([^0-9]|$)') THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Cultural task dependency'; END IF;"
    ]
    return ('-- CANDIDATE: requires authorized maintenance window; never use --force.\n'
        '-- Only tradeskill_recipe_entries.item_id changes. Do not restore player inventories.\n'
        +'\n'.join(setup)+'''
DELIMITER //
CREATE PROCEDURE nightcap_cultural_armor_migrate()
BEGIN
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
 START TRANSACTION;
 IF (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE()
     AND TABLE_NAME IN ('items','tradeskill_recipe','tradeskill_recipe_entries') AND ENGINE='InnoDB') <> 3
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Cultural tables must be transactional'; END IF;
 IF EXISTS (SELECT 1 FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE()
     AND EVENT_OBJECT_TABLE IN ('items','tradeskill_recipe','tradeskill_recipe_entries'))
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Unreviewed cultural table triggers'; END IF;
 '''+'\n '.join(prechecks)+'''
 UPDATE tradeskill_recipe_entries t JOIN nc_cultural_entry g ON t.id=g.id
 SET t.item_id=g.new_id WHERE g.old_id<>g.new_id AND t.item_id=g.old_id;
 '''+f"IF ROW_COUNT() <> {len(changes)} THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Cultural update count mismatch'; END IF;\n "
        +'\n '.join(postchecks)+'''
 COMMIT;
END//
DELIMITER ;
CALL nightcap_cultural_armor_migrate();
DROP PROCEDURE nightcap_cultural_armor_migrate;
DROP TEMPORARY TABLE nc_cultural_recipe,nc_cultural_entry,nc_cultural_item;
''')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot',type=Path)
    parser.add_argument('--catalog',type=Path,default=Path('docs/items/cultural-armor-catalog.json'))
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    snapshot=json.loads(args.snapshot.read_text(encoding='utf-8'))
    catalog=json.loads(args.catalog.read_text(encoding='utf-8'))
    forward,inverse=migration(snapshot,catalog),migration(snapshot,catalog,True)
    args.output.mkdir(parents=True,exist_ok=False)
    for name,data in (('forward.sql',forward),('rollback.sql',inverse)):
        (args.output/name).write_text(data,encoding='utf-8',newline='\n')
    report=dict(applied=False,changed_outputs=len(plan(snapshot,catalog)),
        unique_armor=len({r['base_item_id'] for r in catalog}),
        observed_utc=snapshot['observed_utc'],
        snapshot_sha256=hashlib.sha256(args.snapshot.read_bytes()).hexdigest(),
        catalog_sha256=hashlib.sha256(args.catalog.read_bytes()).hexdigest(),
        forward_sha256=hashlib.sha256(forward.encode()).hexdigest(),
        rollback_sha256=hashlib.sha256(inverse.encode()).hexdigest())
    (args.output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
