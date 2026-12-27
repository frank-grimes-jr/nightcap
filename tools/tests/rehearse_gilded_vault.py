"""Apply, reject drift and reverse with private preimages in network-disabled MariaDB."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from gilded_vault import generate, KEYS, SCOPES, layout
from content_patch import insert, patch_sql

DB = os.getenv('NIGHTCAP_TEST_MYSQLD', 'C:/Program Files/MariaDB 10.11/bin/mysqld.exe')


def block(sql):
    body = sql.split('DELIMITER //\n')[1].split('END //')[0]
    statement = ' '.join(body.splitlines())+' END'
    chunks = [statement[i:i+8000].encode().hex() for i in range(0,len(statement),8000)]
    return '\n'.join(["SET @q='';"]+[f"SET @q=CONCAT(@q,0x{s});" for s in chunks]+["EXECUTE IMMEDIATE @q;"])


def rehearse(capture):
    before = json.loads(Path(capture).read_bytes())
    after = layout(before)
    with tempfile.TemporaryDirectory(prefix='nightcap-vault-') as tmp:
        def run(*lines, error=None):
            result = subprocess.run([DB,'--no-defaults','--bootstrap','--skip-networking','--console',
                '--datadir='+tmp,'--tmpdir='+tmp,'--innodb-buffer-pool-size=16M','--innodb-log-file-size=8M'],
                cwd=tmp,input='\n'.join(lines)+'\n',capture_output=True,text=True,errors='replace',timeout=90)
            log=result.stderr+result.stdout
            if (error and (not result.returncode or error not in log)) or (not error and result.returncode):
                raise RuntimeError(log[-850:])
        schema=[' '.join(before['schemas'][t]['create'].splitlines())+';' for t in SCOPES]
        rows=[insert(t,row) for t,records in before['rows'].items() for row in records]
        go,back = block(generate(before)),block(generate(before,True))
        use='USE vault;'
        run('CREATE DATABASE vault;',use,*schema,
            'CREATE TABLE character_data(zone_instance INT);',
            'CREATE TABLE instance_list_player(id INT);',
            'CREATE TABLE nightcap_treasure_config(id INT,revision INT,sales INT);',
            'INSERT INTO nightcap_treasure_config VALUES (1,2026122601,1);',
            *rows,'INSERT INTO doors(id,doorid,zone,version,name) VALUES(987,220,"somnium",0,"PUBLIC");',
            go,error='Pause treasure sales first')
        run(use,'UPDATE nightcap_treasure_config SET sales=0;',
            "UPDATE doors SET name='DRIFT' WHERE id=999842;",go,error='Court row drift: doors')
        run(use,"UPDATE doors SET name='NCGHOARD' WHERE id=999842;",
            'INSERT INTO instance_list(id,zone,version) VALUES(30708,99,0);',
            go,error='Court count drift: instance_list')
        run(use,'DELETE FROM instance_list WHERE id=30708;',go,block(patch_sql(after,after,KEYS,SCOPES)))
        run(use,go,error='Court row drift: spawn2')
        run(use,'INSERT INTO instance_list_player VALUES(30708);',back,error='Court membership present')
        run(use,'DELETE FROM instance_list_player;',back,block(patch_sql(before,before,KEYS,SCOPES)),
            "BEGIN NOT ATOMIC IF (SELECT COUNT(*) FROM doors WHERE id=987 AND name='PUBLIC')<>1 THEN SIGNAL SQLSTATE '45000'; END IF; END;")
        print(Path(capture).name,'OK. Forward, full postimage, blocked replay and post-visit rollback, exact preimage and public door.')


if __name__ == '__main__':
    if not sys.argv[1:]:
        sys.exit('Provide scoped preimage JSON files for independent rehearsal')
    for path in sys.argv[1:]:
        rehearse(path)
