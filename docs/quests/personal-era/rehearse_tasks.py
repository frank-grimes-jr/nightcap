"""Exercise task SQL in fresh schemas of the existing network-none fixture only."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'tools'))
import personal_era_tasks as p
import rehearse_master_yael as fixture
from pok_hub_migration import insert


def run(before, task_id=p.TASK):
    if task_id == p.VELIOUS:
        fixture.CONTAINER = 'nightcap-velious-journal-rehearsal'
    inspection = json.loads(subprocess.check_output(['docker','inspect',fixture.CONTAINER]))[0]
    if inspection['HostConfig']['NetworkMode'] != 'none' or inspection['HostConfig'].get('PortBindings'):
        raise RuntimeError('Expected isolated fixture')
    if task_id == p.VELIOUS and (not inspection['HostConfig']['AutoRemove'] or
                               any(m['Type'] != 'tmpfs' for m in inspection['Mounts'])):
        raise RuntimeError('Velious rehearsal requires a disposable memory-only data directory')
    sql = fixture.sql
    after = p.plan(before, task_id)
    forward, inverse = p.migration(before, after, task_id), p.migration(after, before, task_id)
    cases = ['roundtrip', 'partial', 'case_drift', 'schema_drift']
    if task_id == p.VELIOUS:
        cases += ['stale_five_activities', 'alternate_phara_dar', 'premature_hail']
    cases += ['before_'+t for t in p.REFERENCES] + ['after_'+t for t in p.REFERENCES]
    results = []
    for case in cases:
        database = 'nightcap_era_'+uuid.uuid4().hex[:12]
        sql('mysql', f'CREATE DATABASE `{database}`;')
        statements = [s['create']+';' for s in before['schemas'].values()]
        sentinel = dict(after['rows']['tasks'][0], id=str(task_id-1), title='Unrelated task sentinel')
        statements.append(insert('tasks', sentinel))
        sql(database, '\n'.join(statements))
        if case.startswith('before_'):
            table=case[7:]; column=p.REFERENCES[table]
            row=p.defaults(before,table);row[column]=str(task_id)
            # Required timestamp fields in historical tables have no default.
            for c in before['schemas'][table]['columns']:
                if (row[c[0]] is None and c[2]=='NO') or str(row[c[0]]).lower().startswith('current_timestamp'):
                    row[c[0]]='2026-12-08 00:00:00' if 'timestamp' in c[1] or 'datetime' in c[1] else '0'
            sql(database,insert(table,row));sql(database,forward,False)
        elif case=='partial':
            sql(database,insert('task_activities',after['rows']['task_activities'][0]));sql(database,forward,False)
        elif case=='schema_drift':
            sql(database,'ALTER TABLE tasks ADD unexpected INT DEFAULT 0;');sql(database,forward,False)
        elif case=='stale_five_activities':
            # Model the prior candidate, which went directly to a step-1 hail.
            old_task = dict(after['rows']['tasks'][0],
                            description='Defeat Venril Sathir, Trakanon, Drusella Sathir, and either Gorenaire or Talendor after accepting this quest. Public encounters and personal Raid objectives count. Gorenaire and Talendor are public only. Hail the Ancient Chronicler in East Commonlands to earn Velious access when the server opens it.')
            activities = after['rows']['task_activities']
            old_rows = activities[:4] + [dict(activities[5], activityid='4', step='1')]
            sql(database, '\n'.join([insert('tasks', old_task)] + [insert('task_activities', row) for row in old_rows]))
            sql(database, forward, False)
            sql(database, inverse, False)
            assert sql(database, 'SELECT COUNT(*) FROM tasks WHERE '+p.exact(old_task)+';').strip() == '1'
            assert sql(database, 'SELECT COUNT(*) FROM task_activities WHERE taskid=9841;').strip() == '5'
            for row in old_rows:
                assert sql(database, 'SELECT COUNT(*) FROM task_activities WHERE '+p.exact(row)+';').strip() == '1'
        else:
            sql(database,forward)
            for table,rows in after['rows'].items():
                assert int(sql(database,f'SELECT COUNT(*) FROM `{table}` WHERE {before["scopes"][table]};'))==len(rows)
                for row in rows:
                    assert sql(database,f'SELECT COUNT(*) FROM `{table}` WHERE {p.exact(row)};').strip()=='1'
            sql(database,forward,False) # replay deliberately refuses
            if case.startswith('after_'):
                table=case[6:];column=p.REFERENCES[table];row=p.defaults(before,table);row[column]=str(task_id)
                for c in before['schemas'][table]['columns']:
                    if (row[c[0]] is None and c[2]=='NO') or str(row[c[0]]).lower().startswith('current_timestamp'):
                        row[c[0]]='2026-12-08 00:00:00' if 'timestamp' in c[1] or 'datetime' in c[1] else '0'
                sql(database,insert(table,row));sql(database,inverse,False)
            elif case=='case_drift':
                sql(database,f'UPDATE tasks SET title=LOWER(title) WHERE id={task_id};');sql(database,inverse,False)
            elif case in ('alternate_phara_dar','premature_hail'):
                activity, change = ((4, "npc_match_list='108048'") if case == 'alternate_phara_dar'
                                    else (5, 'step=1'))
                sql(database, f'UPDATE task_activities SET {change} WHERE taskid=9841 AND activityid={activity};')
                sql(database, inverse, False)
                assert sql(database, 'SELECT COUNT(*) FROM task_activities WHERE taskid=9841;').strip() == '6'
                assert sql(database, f'SELECT COUNT(*) FROM task_activities WHERE taskid=9841 AND activityid={activity} AND {change};').strip() == '1'
            else:
                sql(database,inverse)
                assert sql(database,f'SELECT COUNT(*) FROM tasks WHERE id={task_id};').strip()=='0'
                assert sql(database,f'SELECT COUNT(*) FROM task_activities WHERE taskid={task_id};').strip()=='0'
        assert sql(database,'SELECT COUNT(*) FROM tasks WHERE '+p.exact(sentinel)+';').strip()=='1'
        results.append(dict(case=case,status='PASS'))
    return dict(status='PASS',environment=before['environment'],task=task_id,cases=results,
                forward_sha256=hashlib.sha256(forward.encode()).hexdigest(),rollback_sha256=hashlib.sha256(inverse.encode()).hexdigest(),
                scope='Fresh network-none fixture schemas only; no live PEQ mutations or player rows')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--task',type=int,choices=[p.TASK,p.VELIOUS],default=p.TASK)
    args=parser.parse_args()
    if args.output.exists():raise ValueError('Fresh evidence path required')
    args.output.write_text(json.dumps(run(json.loads(args.before.read_bytes()),args.task),indent=2)+'\n',encoding='utf-8')
