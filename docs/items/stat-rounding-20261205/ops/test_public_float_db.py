"""Real MariaDB red/green regression in a new no-network/no-port tmpfs container."""
import gzip
import hashlib
import json
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

import public_float

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
LABEL='nightcap.item-float-regression'


def main():
    token=uuid.uuid4().hex[:12];name='nightcap-round-float-test-'+token
    pin=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    run=lambda args,**kw:subprocess.run(args,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=90,**kw).stdout
    image=run(['docker','image','inspect','--format','{{.Id}}','mariadb:10.11']).decode().strip()
    container=None
    folder=ROOT/'artifacts/stat-rounding-20261205'/('float-regression-'+token);folder.mkdir(parents=True)
    try:
        container=run(['docker','run','-d','--pull','never','--name',name,'--label',LABEL+'='+pin,
            '--network','none','--read-only','--tmpfs','/var/lib/mysql:rw,size=256m',
            '--tmpfs','/run/mysqld:rw,size=16m','--tmpfs','/tmp:rw,size=16m',
            '-e','MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1','-e','MARIADB_ROOT_HOST=localhost','-e','MARIADB_DATABASE=peq',
            image,'--innodb-buffer-pool-size=16M','--innodb-log-file-size=16M','--max-connections=10','--skip-log-bin']).decode().strip()
        deadline=time.monotonic()+90
        while True:
            try:
                if run(['docker','exec',container,'cat','/proc/1/comm']).strip() not in (b'mariadbd',b'mysqld'):
                    raise subprocess.CalledProcessError(1,['initialization-still-running'])
                run(['docker','exec',container,'mariadb','-uroot','-N','peq','-e','SELECT 1;']);break
            except subprocess.CalledProcessError:
                assert time.monotonic()<deadline;time.sleep(1)
        state=json.loads(run(['docker','inspect',container]))[0]
        assert state['Image']==image and not state['HostConfig']['PortBindings'] and state['HostConfig']['NetworkMode']=='none'
        def query(statement,db='peq'):
            return run(['docker','exec','-i',container,'mariadb','-uroot','--batch','--raw','-N',db],input=statement.encode()).decode().strip()
        query('CREATE DATABASE source_fixture;')
        source=lambda sql:query(sql,'source_fixture')
        source("""CREATE TABLE nightcap_dungeon_spawns(zone_id INT NOT NULL,spawn_id INT NOT NULL,x FLOAT,y FLOAT,z FLOAT,heading FLOAT,protected_text VARCHAR(100),PRIMARY KEY(zone_id,spawn_id)) ENGINE=InnoDB;
INSERT INTO nightcap_dungeon_spawns VALUES(48,9000000,587.943481,1092.428833,-98.216331,125.75,'unchanged'),(48,9000001,NULL,0,-0.1,0.123456789,'null and fractions');
CREATE TABLE items(id INT NOT NULL,sellrate FLOAT,protected_text VARCHAR(100),UNIQUE KEY id(id)) ENGINE=InnoDB;
INSERT INTO items VALUES(1,1.23456789,'protected'),(2,NULL,'still protected');
CREATE TABLE text_keys(part VARCHAR(30) NOT NULL,sequence INT NOT NULL,fval FLOAT,protected_text VARCHAR(100),UNIQUE KEY part_sequence(part,sequence)) ENGINE=InnoDB;
INSERT INTO text_keys VALUES(CONVERT(UNHEX('7127756F7465') USING utf8mb4),7,123.456789,'apostrophe key'),('regular',8,-0.000123456789,'small negative');""")
        tables=('items','nightcap_dungeon_spawns','text_keys')
        precision=public_float.capture(source,tables,('private_schema_only',),folder/'precision')
        contract='SELECT COUNT(*) FROM nightcap_dungeon_spawns WHERE zone_id=48 AND spawn_id=9000000 AND ABS(x-587.943481)<0.0001 AND ABS(y-1092.428833)<0.0001 AND ABS(z-(-98.216331))<0.0001;'
        assert source(contract)=='1'
        dump=run(['docker','exec',container,'mariadb-dump','-uroot','--single-transaction','--skip-lock-tables','--skip-add-locks','--skip-triggers','source_fixture',*tables])
        (folder/'synthetic-dump.sql.gz').write_bytes(gzip.compress(dump,mtime=0))
        query(dump.decode())
        assert query(contract)=='0', 'Plain dump unexpectedly kept enough coordinate precision'
        before={m['table']:public_float.digest(public_float.values(query,m)) for m in precision}
        assert any(before[m['table']]!=m['sha256'] for m in precision)
        proof=public_float.restore_verified(source,query,precision,folder/'precision')
        assert query(contract)=='1'
        checks=[]
        for table in tables:
            original=source('CHECKSUM TABLE `'+table+'` EXTENDED;').split('\t')[-1]
            restored=query('CHECKSUM TABLE `'+table+'` EXTENDED;').split('\t')[-1]
            assert original==restored, 'Full restored table differs: '+table
            checks.append(dict(table=table,checksum=original))
        source('UPDATE items SET sellrate=0.3 WHERE id=1;')
        try:public_float.restore_verified(source,query,precision,folder/'precision')
        except AssertionError as error:assert 'source drift' in str(error)
        else:raise AssertionError('Concurrent source drift accepted')
        source('CREATE TABLE unsafe_float(f FLOAT,key_maybe_null INT NULL,UNIQUE KEY nullable_key(key_maybe_null));')
        try:public_float.schema(source,'unsafe_float')
        except AssertionError as error:assert 'unique key' in str(error)
        else:raise AssertionError('Unsafe nullable unique key accepted')
        result=dict(status='PASS',image=image,container_isolation='network none, no ports, read-only root, tmpfs data',
            plain_dump_contract='FAIL as expected',restored_contract='PASS',full_table_checksums=checks,
            concurrent_source_drift='rejected',nullable_unique_key='rejected',precision=proof,
            original_dump_coordinate_example={'x':'587.943','y':'1092.43','z':'-98.2163'},
            public_float_sha256=hashlib.sha256((HERE/'public_float.py').read_bytes()).hexdigest())
        (folder/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        (HERE/'public-float-db-verification.json').write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps({'status':'PASS','tables':len(tables),'red_then_green':True,'evidence':str(folder/'result.json')}))
    finally:
        if container:
            state=json.loads(run(['docker','inspect',container]))[0]
            assert state['Id']==container and state['Name']=='/'+name and state['Config']['Labels'].get(LABEL)==pin
            assert state['Image']==image and state['HostConfig']['NetworkMode']=='none'
            run(['docker','rm','-f',container])


if __name__=='__main__':main()
