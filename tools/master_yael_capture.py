"""Read-only scoped public-content snapshot for Master Yael restoration."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SPAWN_ID = 9310000
GROUP_ID = 9310000
SCOPES = {
    'spawngroup': f'id={GROUP_ID}',
    'spawnentry': f'spawngroupID={GROUP_ID} OR npcID=39138',
    'spawn2': f'id={SPAWN_ID} OR spawngroupID={GROUP_ID}',
}
PROTECTED = {
    'npc_types': 'id IN (39138,39115,39162)',
    'loottable': 'id=11768',
    'loottable_entries': 'loottable_id=11768',
    'lootdrop': 'id IN (SELECT lootdrop_id FROM loottable_entries WHERE loottable_id=11768)',
    'lootdrop_entries': 'lootdrop_id IN (SELECT lootdrop_id FROM loottable_entries WHERE loottable_id=11768)',
    'nightcap_dungeon_spawns': 'zone_id=39',
}
CHECKS = {
    'disabled': f'SELECT COUNT(*) FROM spawn2_disabled WHERE spawn2_id={SPAWN_ID}',
    'respawns': f'SELECT COUNT(*) FROM respawn_times WHERE id={SPAWN_ID}',
    'saved_spawns': f'SELECT COUNT(*) FROM zone_state_spawns WHERE spawn2_id={SPAWN_ID}',
}


def read(sql, environment):
    # This module never applies SQL. Reject mutation commands before transport.
    for statement in sql.split(';'):
        statement = statement.strip()
        if statement and not statement.startswith(('SELECT ', 'SHOW ', 'START TRANSACTION', 'ROLLBACK')):
            raise ValueError('Read-only capture statement required')
    if environment == 'local':
        command = ['docker','compose','exec','-T','mariadb','mariadb',
                   '--defaults-extra-file=/run/local-secrets/client.cnf','-BN','--raw','peq']
        result = subprocess.run(command,cwd='E:/EQ_Local_Dev/akk-stack',input=sql.encode(),
                                capture_output=True,check=True,timeout=180)
    else:
        sys.path.insert(0,str(ROOT/'docs/releases/thj-aa-completion/ops'))
        from transport import SSH
        code = "import subprocess,sys\np=subprocess.run(['docker','compose','exec','-T','db','mariadb','--defaults-extra-file=/run/secrets/db_backup_config','-BN','--raw','peq'],cwd='/opt/nightcap/deploy/production',input="+repr(sql.encode())+",stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=180)\nsys.stdout.buffer.write(p.stdout)\n"
        result = subprocess.run([*SSH,'sudo -n python3 -B -'],input=code.encode(),capture_output=True,check=True,timeout=200)
    return result.stdout.decode()


def capture(environment, output):
    if output.exists():
        raise ValueError('Use a fresh capture path')
    schemas = {}
    scopes = {**SCOPES,**PROTECTED}
    statements = ['START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;']
    for table,scope in scopes.items():
        columns = [line.split('\t') for line in read('SHOW COLUMNS FROM '+table+';',environment).splitlines()]
        create = read('SHOW CREATE TABLE '+table+';',environment).split('\t',1)[1].strip()
        schemas[table] = dict(columns=columns,create=create)
        fields = ','.join("'%s',CAST(`%s` AS CHAR)" % (c[0],c[0]) for c in columns)
        exact = ','.join("'%s',CAST(`%s` AS DOUBLE)" % (c[0],c[0]) for c in columns if c[1].startswith('float'))
        statements.append(f"SELECT '{table}',JSON_OBJECT({fields}),JSON_OBJECT({exact}) FROM `{table}` WHERE {scope};")
    # Existing Hole population is protected but deliberately outside write scopes.
    statements.append("SELECT 'hole_spawns',JSON_OBJECT('id',id,'group',spawngroupID,'x',CAST(x AS DOUBLE),'y',CAST(y AS DOUBLE),'z',CAST(z AS DOUBLE),'heading',CAST(heading AS DOUBLE),'version',version,'min_expansion',min_expansion,'max_expansion',max_expansion),JSON_OBJECT() FROM spawn2 WHERE zone='hole' ORDER BY id;")
    for name,sql in CHECKS.items():
        statements.append(sql.replace('SELECT COUNT(*)',f"SELECT 'check_{name}',JSON_OBJECT('count',COUNT(*)),JSON_OBJECT()")+';')
    statements.append('ROLLBACK;')
    rows={table:[] for table in [*scopes,'hole_spawns']}
    precise={table:[] for table in rows}
    checks={}
    for line in read('\n'.join(statements),environment).splitlines():
        table,row,exact=line.split('\t')
        if table.startswith('check_'):
            checks[table[6:]]=json.loads(row)['count']
        else:
            rows[table].append(json.loads(row));precise[table].append(json.loads(exact))
    result=dict(environment=environment,captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                scopes=SCOPES,protected=PROTECTED,schemas=schemas,rows=rows,precise=precise,checks=checks)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps(dict(path=str(output),sha256=hashlib.sha256(output.read_bytes()).hexdigest(),
                         counts={t:len(r) for t,r in rows.items()},checks=checks)))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--environment',choices=['local','production'],required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    capture(args.environment,args.output)
