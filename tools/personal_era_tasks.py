"""Read-only task capture and guarded SQL compiler. Never applies a migration."""
import argparse
import copy
import datetime
import json
from pathlib import Path

from master_yael_capture import read
from pok_hub_migration import sql_value, insert

TASK = 9840
VELIOUS = 9841


def scopes_for(task_id):
    if task_id not in (TASK, VELIOUS):
        raise ValueError('Unknown progression task')
    return {'tasks': f'id={task_id}', 'task_activities': f'taskid={task_id}'}


SCOPES = scopes_for(TASK)
REFERENCES = {
    'character_tasks': 'taskid', 'character_activities': 'taskid', 'character_enabledtasks': 'taskid',
    'completed_tasks': 'taskid', 'tasksets': 'taskid',
    'character_task_timers': 'task_id', 'shared_tasks': 'task_id',
    'completed_shared_tasks': 'task_id',
}


def capture(environment, task_id=TASK):
    scopes = scopes_for(task_id)
    schemas = {}
    statements = ['START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;']
    for table in (*SCOPES, *REFERENCES):
        columns = [line.split('\t') for line in read(f'SHOW COLUMNS FROM `{table}`;', environment).splitlines()]
        if columns and len(columns[-1]) == 5:
            columns[-1].append('')
        if any(len(c) != 6 for c in columns):
            raise ValueError('Unexpected schema transport')
        schemas[table] = {'columns': columns, 'create': read(f'SHOW CREATE TABLE `{table}`;', environment).split('\t', 1)[1].strip()}
        if table in SCOPES:
            fields = ','.join(sql_value(c[0])+f',CAST(`{c[0]}` AS CHAR)' for c in columns)
            statements.append(f"SELECT '{table}',JSON_OBJECT({fields}) FROM `{table}` WHERE {scopes[table]};")
        else:
            statements.append(f"SELECT '{table}',COUNT(*) FROM `{table}` WHERE `{REFERENCES[table]}`={task_id};")
    statements.append('ROLLBACK;')
    result = dict(environment=environment, captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  schemas=schemas, scopes=scopes, references=REFERENCES, rows={t: [] for t in scopes}, counts={})
    for line in read('\n'.join(statements), environment).splitlines():
        table, value = line.split('\t', 1)
        if table in SCOPES:
            result['rows'][table].append(json.loads(value))
        else:
            result['counts'][table] = int(value)
    return result


def defaults(before, table):
    return {c[0]: None if c[4] == 'NULL' else c[4].strip("'") for c in before['schemas'][table]['columns']}


def plan(before, task_id=TASK):
    if before['scopes'] != scopes_for(task_id) or before['references'] != REFERENCES or set(before['rows']) != set(SCOPES):
        raise ValueError('Unexpected capture scope')
    if set(before['counts']) != set(REFERENCES) or any(before['counts'].values()):
        raise ValueError('Reserved task has active/history/reference use')
    if any(before['rows'].values()):
        raise ValueError('Reserved task content is occupied')
    after = copy.deepcopy(before)
    task = defaults(before, 'tasks')
    task.update(id='9840', type='2', title='The Road to Kunark', min_level='50', max_level='0',
                duration='0', repeatable='0', enabled='1', reward_text='', reward_id_list='',
                cash_reward='0', exp_reward='0', reward_points='0', reward_point_type='0',
                faction_reward='0', faction_amount='0', completion_emote='',
                description='Defeat Nagafen, Vox, Master Yael, and either Innoruuk or Cazic-Thule after accepting this quest. Return to the Ancient Chronicler. Eligible public encounters and personal Raid objectives count; Master Yael is public-only. Completion earns personal Kunark eligibility, subject to the server release schedule.')
    objectives = [
        ('Lord Nagafen', '32040', '32'), ('Lady Vox', '73057', '73'),
        ('Master Yael', '39138', '39'), ('Innoruuk or Cazic-Thule', '76007|72003', '72;76;186'),
        ('The Ancient Chronicler', '999220', '22'),
    ]
    if task_id == VELIOUS:
        task.update(id=str(task_id), title='The Road to Velious', min_level='60',
                    description=("After accepting this quest, defeat Venril Sathir, Trakanon and Drusella Sathir in public or earn their personal Raid objectives. "
                                 "Also defeat either Gorenaire or Talendor in public. Complete these four objectives in any order. "
                                 "Then defeat Phara Dar in public Veeshan's Peak and hail the Ancient Chronicler in East Commonlands. "
                                 "Velious access follows the server release schedule."))
        objectives = [
            ('Venril Sathir', '102112', '102'),
            ('Trakanon', '89154', '89'),
            ('Drusella Sathir', '105153', '105'),
            ('Gorenaire or Talendor', '86014|91093', '86;91'),
            ('Phara Dar', '108510', '108'),
            ('The Ancient Chronicler', '999220', '22'),
        ]
    after['rows']['tasks'] = [task]
    activities = []
    for activity, (name, npcs, zones) in enumerate(objectives):
        # Both journeys start with four parallel objectives. Each subsequent
        # objective is a separate step, with a public Chronicler hail last.
        step = max(0, activity - 3)
        hail = activity == len(objectives) - 1
        row = defaults(before, 'task_activities')
        row.update(taskid=str(task_id), activityid=str(activity), req_activity_id='-1',
                   step=str(step), activitytype='4' if hail else '2',
                   target_name=name, goalmethod='0', goalcount='1', npc_match_list=npcs,
                   zones=zones, zone_version='0' if step else '-1', optional='0',
                   description_override=('Speak with ' if hail else 'Defeat ') + name)
        activities.append(row)
    after['rows']['task_activities'] = activities
    for table in SCOPES:
        expected = {c[0] for c in before['schemas'][table]['columns']}
        if any(set(r) != expected for r in after['rows'][table]):
            raise ValueError('Task schema does not match reviewed contract')
    return after


def exact(row):
    return ' AND '.join(f'BINARY CAST(`{k}` AS CHAR) <=> BINARY {sql_value(v)}' for k, v in row.items())


def migration(before, after, task_id=TASK):
    scopes = scopes_for(task_id)
    if before['scopes'] != scopes or after['scopes'] != scopes:
        raise ValueError('Unexpected migration task')
    empty, populated = (after, before) if before['rows']['tasks'] else (before, after)
    if populated != plan(empty, task_id):
        raise ValueError('Unexpected migration content')
    lines = ['-- Closed game runtime and a fresh full backup required. Do not replay after progress.',
             'DELIMITER //', 'BEGIN NOT ATOMIC', 'DECLARE n BIGINT;',
             'DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;',
             'SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;', 'START TRANSACTION;']
    def require(query, count, message):
        lines.extend([query + ';', f"IF n<>{count} THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='{message}'; END IF;"])
    for table in (*SCOPES, *REFERENCES):
        require(f"SELECT COUNT(*) INTO n FROM information_schema.tables WHERE table_schema=DATABASE() AND table_name='{table}' AND engine='InnoDB'", 1, 'Unsafe storage '+table)
        require(f"SELECT COUNT(*) INTO n FROM information_schema.triggers WHERE trigger_schema=DATABASE() AND event_object_table='{table}'", 0, 'Unexpected trigger '+table)
        columns = before['schemas'][table]['columns']
        require(f"SELECT COUNT(*) INTO n FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='{table}'", len(columns), 'Schema column count drift '+table)
        for position, c in enumerate(columns, 1):
            # Defaults do not participate: every inserted field is explicit.
            fields = dict(column_name=c[0], column_type=c[1], is_nullable=c[2], column_key=c[3], extra=c[5])
            condition = ' AND '.join(f'BINARY `{k}` <=> BINARY {sql_value(v)}' for k, v in fields.items())
            require(f"SELECT COUNT(*) INTO n FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='{table}' AND ordinal_position={position} AND {condition}", 1, 'Schema drift '+table)
    for table, column in REFERENCES.items():
        require(f'SELECT COUNT(*) INTO n FROM `{table}` WHERE `{column}`={task_id} FOR UPDATE', 0, 'Task reference prevents migration '+table)
    for table, scope in scopes.items():
        require(f'SELECT COUNT(*) INTO n FROM `{table}` WHERE {scope} FOR UPDATE', len(before['rows'][table]), 'Task content count drift '+table)
        for row in before['rows'][table]:
            require(f'SELECT COUNT(*) INTO n FROM `{table}` WHERE {exact(row)}', 1, 'Task content row drift '+table)
    # No deletion of personal state. Inverse removes the child content first.
    for table in reversed(SCOPES):
        if before['rows'][table]:
            lines.append(f'DELETE FROM `{table}` WHERE {scopes[table]};')
    for table in SCOPES:
        lines.extend(insert(table, row) for row in after['rows'][table])
    lines.extend(['COMMIT;', 'END //', 'DELIMITER ;', ''])
    return '\n'.join(lines)


def package(before, output, task_id=TASK):
    after = plan(before, task_id)
    output.mkdir(parents=True, exist_ok=False)
    for name, value in [('before.json', before), ('after.json', after)]:
        (output/name).write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8', newline='\n')
    for name, sql in [('forward.sql', migration(before, after, task_id)), ('rollback.sql', migration(after, before, task_id))]:
        (output/name).write_text(sql, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--environment', choices=['local', 'production'])
    parser.add_argument('--before', type=Path)
    parser.add_argument('--task', type=int, choices=[TASK, VELIOUS], default=TASK)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if bool(args.environment) == bool(args.before):
        parser.error('Choose exactly one of --environment (read only) or --before')
    package(capture(args.environment, args.task) if args.environment else json.loads(args.before.read_bytes()), args.output, args.task)
