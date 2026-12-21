"""Read-only production capture for a reviewed cultural armor catalog.

Uses the existing SSH/database secret configuration; never prints credentials.
No writes or migration execution are supported. Run from the repository root.
"""
import argparse
import json
from pathlib import Path
import subprocess


REMOTE = r'''
import datetime, json, re, subprocess
catalog = CATALOG_LITERAL
recipes = ','.join(str(r['recipe_id']) for r in catalog)
items = ','.join(str(v) for r in catalog for v in (r['base_item_id'], r['ascended_item_id']))
mapping = {r['entry_id']:r['ascended_item_id'] for r in catalog}
cmd = ['docker','compose','exec','-T','db','mariadb',
       '--defaults-extra-file=/run/secrets/db_backup_config','--batch','--raw',
       '--skip-column-names','--default-character-set=utf8mb4','peq']
def sql(query):
    r = subprocess.run(cmd,cwd='/opt/nightcap/deploy/production',
        input='SET TRANSACTION READ ONLY; START TRANSACTION WITH CONSISTENT SNAPSHOT; '+query+' ROLLBACK;',
        text=True,capture_output=True,timeout=120)
    if r.returncode: raise RuntimeError(r.stderr[-1500:])
    return r.stdout.splitlines()
tables = {'recipe':('tradeskill_recipe','id IN ('+recipes+')'),
          'entry':('tradeskill_recipe_entries','recipe_id IN ('+recipes+')'),
          'item':('items','id IN ('+items+')')}
columns = {}
column_types = {}
for key,(table,scope) in tables.items():
    columns[key] = sql("SELECT COLUMN_NAME FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='"+table+"' ORDER BY ORDINAL_POSITION;")
    assert columns[key] and all(re.fullmatch('[A-Za-z_][A-Za-z0-9_]*',c) for c in columns[key])
    column_types[key] = [json.loads(v) for v in sql("SELECT JSON_OBJECT('name',COLUMN_NAME,'type',COLUMN_TYPE) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='"+table+"' ORDER BY ORDINAL_POSITION;")]
queries=[]
for key,(table,scope) in tables.items():
    cs=columns[key]
    fields=','.join("'%s',`%s`"%(c,c) for c in cs)
    before='SHA2(JSON_ARRAY('+','.join('`'+c+'`' for c in cs)+'),256)'
    expressions=['`'+c+'`' for c in cs]
    if key=='entry':
        expressions[cs.index('item_id')]='CASE id '+''.join(' WHEN %d THEN %d'%pair for pair in mapping.items())+' ELSE item_id END'
    after='SHA2(JSON_ARRAY('+','.join(expressions)+'),256)'
    queries.append("SELECT '"+key+"',JSON_OBJECT("+fields+"),"+before+','+after+' FROM '+table+' WHERE '+scope+' ORDER BY id;')
queries.append("SELECT 'consumer',JSON_OBJECT('id',id,'recipe_id',recipe_id,'item_id',item_id,'componentcount',componentcount) FROM tradeskill_recipe_entries WHERE componentcount>0 AND item_id IN ("+items+');')
queries.append("SELECT 'task',JSON_OBJECT('taskid',taskid,'activityid',activityid,'item_id_list',item_id_list,'item_list',item_list) FROM task_activities ORDER BY taskid,activityid;")
result={'observed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'environment':'production','columns':columns,'column_types':column_types,'recipe':[],'entry':[],'item':[],'consumer':[],'task':[]}
# All content rows in one consistent transaction; schema is separately guarded.
for line in sql(' '.join(queries)):
    key,data,*hashes=line.split('\t')
    row=json.loads(data)
    if hashes: row.update(before_hash=hashes[0],after_hash=hashes[1])
    result[key].append(row)
print(json.dumps(result))
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, default=Path('docs/items/cultural-armor-catalog.json'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    catalog = json.loads(args.catalog.read_text(encoding='utf-8'))
    for row in catalog:
        for key in ('recipe_id', 'entry_id', 'base_item_id', 'ascended_item_id'):
            if type(row[key]) is not int or row[key] <= 0:
                raise ValueError('Invalid catalog ID')
    remote = REMOTE.replace('CATALOG_LITERAL', repr(catalog))
    result = subprocess.run(['ssh','-i','C:/Users/verre/.ssh/nightcap_ovh',
        '-o','BatchMode=yes','-o','ConnectTimeout=10','-o','StrictHostKeyChecking=yes',
        'ubuntu@135.148.47.202','sudo -n python3 -'], input=remote,
        text=True,capture_output=True,timeout=180)
    if result.returncode:
        raise RuntimeError(result.stderr[-1500:])
    data = json.loads(result.stdout)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(data),encoding='utf-8')
    print(json.dumps({k:len(data[k]) for k in ('recipe','entry','item','consumer','task')}))


if __name__ == '__main__':
    main()
