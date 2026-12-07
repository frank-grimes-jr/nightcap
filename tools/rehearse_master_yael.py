"""Run restoration SQL only against the named network-isolated fixture container."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from master_yael import generate, KEYS, PROTECTED
from pok_hub_migration import insert

CONTAINER='nightcap-yael-rehearsal-20261206'


def sql(database, statement, success=True):
    result=subprocess.run(['docker','exec','-i',CONTAINER,'mariadb','-uroot','-BN','--raw',database],
                          input=statement.encode(),capture_output=True,timeout=90)
    if success and result.returncode:
        raise RuntimeError(result.stderr.decode()[-2000:])
    if not success and not result.returncode:
        raise AssertionError('Expected guarded SQL rejection')
    return result.stdout.decode()


def seed(before, database):
    # Fresh named schemas only: never DROP or replace an existing fixture.
    sql('mysql',f'CREATE DATABASE `{database}`;')
    parts=[]
    for table,schema in before['schemas'].items():
        parts.append(schema['create']+';')
        parts.extend(insert(table,row) for row in before['rows'][table])
    for table,field in [('spawn2_disabled','spawn2_id'),('respawn_times','id'),('zone_state_spawns','spawn2_id')]:
        parts.append(f'CREATE TABLE `{table}` (`{field}` INT NOT NULL) ENGINE=InnoDB;')
    # Unrelated spawn sentinel proves operations do not empty the zone/table.
    parts.append("INSERT INTO spawn2(id,zone,spawngroupID,x,y,z) VALUES(999,'hole',999,1,2,3);")
    sql(database,'\n'.join(parts))


def fingerprint(database, before):
    queries=[]
    for table in PROTECTED:
        columns=[c[0] for c in before['schemas'][table]['columns']]
        fields=','.join("'%s',CAST(`%s` AS CHAR)"%(c,c) for c in columns)
        queries.append(f'SELECT JSON_OBJECT({fields}) FROM `{table}` ORDER BY 1;')
    queries.append('SELECT id,zone,spawngroupID,x,y,z FROM spawn2 WHERE id=999;')
    return hashlib.sha256(sql(database,'\n'.join(queries)).encode()).hexdigest()


def run(before, placement, prefix):
    inspection=json.loads(subprocess.check_output(['docker','inspect',CONTAINER]))[0]
    if inspection['HostConfig']['NetworkMode']!='none' or inspection['HostConfig'].get('PortBindings'):
        raise ValueError('Fixture must have no network or published ports')
    after,forward,inverse=generate(before,placement)
    cases=[]
    for name in ['roundtrip','loot_drift','partial','saved_before','saved_after']:
        database=prefix+'_'+name
        seed(before,database)
        original=fingerprint(database,before)
        if name=='roundtrip':
            sql(database,forward)
            for table in KEYS:
                assert sql(database,f'SELECT COUNT(*) FROM `{table}` WHERE '+before['scopes'][table]+';').strip()=='1'
            sql(database,forward)  # exact replay is a no-op before activity
            assert fingerprint(database,before)==original
            sql(database,inverse)
            for table in KEYS:
                assert sql(database,f'SELECT COUNT(*) FROM `{table}` WHERE '+before['scopes'][table]+';').strip()=='0'
            assert fingerprint(database,before)==original
        elif name=='loot_drift':
            sql(database,'UPDATE loottable_entries SET probability=99 WHERE loottable_id=11768 LIMIT 1;')
            sql(database,forward,False)
            assert sql(database,'SELECT COUNT(*) FROM spawn2 WHERE id=9310000;').strip()=='0'
        elif name=='partial':
            sql(database,insert('spawngroup',after['rows']['spawngroup'][0]))
            sql(database,forward,False)
            assert sql(database,'SELECT COUNT(*) FROM spawnentry WHERE spawngroupID=9310000;').strip()=='0'
        elif name=='saved_before':
            sql(database,'INSERT INTO zone_state_spawns VALUES(9310000);')
            sql(database,forward,False)
            assert fingerprint(database,before)==original
        elif name=='saved_after':
            sql(database,forward)
            sql(database,'INSERT INTO respawn_times VALUES(9310000);')
            sql(database,inverse,False)
            assert sql(database,'SELECT COUNT(*) FROM spawn2 WHERE id=9310000;').strip()=='1'
            assert fingerprint(database,before)==original
        cases.append(dict(case=name,status='PASS',database=database))
    return dict(status='PASS',scope='Isolated real MariaDB public-content SQL rehearsal; not runtime installation',cases=cases,
                forward_sha256=hashlib.sha256(forward.encode()).hexdigest(),rollback_sha256=hashlib.sha256(inverse.encode()).hexdigest())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before',type=Path,required=True)
    parser.add_argument('--placement',type=Path,required=True)
    parser.add_argument('--prefix',required=True)
    parser.add_argument('--output',type=Path,required=True)
    a=parser.parse_args()
    if not a.prefix.startswith('yael_') or not a.prefix.replace('_','').isalnum():raise ValueError('Fixture prefix required')
    if a.output.exists():raise ValueError('Use a fresh receipt path')
    result=run(json.loads(a.before.read_bytes()),json.loads(a.placement.read_bytes()),a.prefix)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps(result))
