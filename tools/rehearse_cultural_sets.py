"""Rehearse the exact stat migration and inverse in a temporary private MariaDB."""
import json
from pathlib import Path
import subprocess
import sys
import time
import uuid
from cultural_sets import generate, COLUMNS, require
from rehearse_cultural_armor import literal

def main(source, output, report):
    data=json.loads(source.read_bytes())
    meta=generate(source, output)
    stats=json.loads((output/'stats.json').read_bytes())
    updates={r['id']:r['after'] for r in stats}
    forward,rollback=[(output/f'{name}.sql').read_text() for name in ('forward','rollback')]
    command=['docker','run','-d','--rm','--pull=never','--network=none','--tmpfs','/var/lib/mysql:rw,size=768m',
        '-e','MARIADB_DATABASE=fixture','-e','MARIADB_RANDOM_ROOT_PASSWORD=1',
        '-e','MARIADB_USER=fixture','-e','MARIADB_PASSWORD='+uuid.uuid4().hex,
        'mariadb@sha256:7f22313fc130a377a44999965bcb0a08dd5b21e8502824c1b864f792f9bc66ab','--skip-networking']
    cid=subprocess.check_output(command,text=True).strip()
    cmd=['docker','exec','-i',cid,'sh','-c',
         'MYSQL_PWD="$MARIADB_PASSWORD" exec mariadb -ufixture -BN --raw --default-character-set=utf8mb4 fixture']
    def run(sql,fail=False):
        r=subprocess.run(cmd,input=sql.encode(),capture_output=True,timeout=100)
        if fail:
            require(r.returncode!=0 and b'ERROR 1644' in r.stderr and b'Cultural armor' in r.stderr,r.stderr[-320:])
            run('DROP PROCEDURE IF EXISTS nc_culture_stats;')
        elif r.returncode:
            raise ValueError(r.stderr[-450:])
        return r.stdout
    cols=data['columns']['item']
    def read():
        fields=','.join('`'+k+'`' for k in cols)
        return [json.loads(line) for line in run('SELECT JSON_ARRAY('+fields+') FROM items ORDER BY id;').splitlines()]
    try:
        for _ in range(90):
            if subprocess.check_output(['docker','exec',cid,'cat','/proc/1/comm']).strip()==b'mariadbd':
                if subprocess.run(cmd,input=b'SELECT 1;',capture_output=True).returncode==0:
                    break
            time.sleep(1)
        else:
            raise RuntimeError('fixture not ready')
        require(b'10.11.19' in run('SELECT VERSION();'),'wrong fixture version')
        defs=','.join('`'+c['name']+'` '+c['type']+' NULL' for c in data['column_types']['item'])
        run('CREATE TABLE items ('+defs+',PRIMARY KEY(id)) ENGINE=InnoDB;')
        values=['('+','.join(literal(r[c]) for c in cols)+')' for r in data['item']]
        run('\n'.join('INSERT INTO items VALUES '+','.join(values[n:n+100])+';' for n in range(0,len(values),100)))
        original=read()
        require(len(original)==1888,'fixture missing rows')
        expected=[[(updates.get(row[cols.index('id')],{}).get(k,v)) for k,v in zip(cols,row)] for row in original]
        run(forward)
        require(read()==expected,'unexpected forward diff')
        run(forward,True)
        require(read()==expected,'mutated on replay')
        run(rollback)
        require(read()==original,'rollback failed')
        run(rollback,True)
        require(read()==original,'mutated on duplicate rollback')
        for field in ('hp','deity','augslot1type','heroic_str'):
            run('UPDATE items SET '+field+'='+field+'+1 WHERE id=623414;')
            touched=read()
            run(forward,True)
            require(read()==touched,'mutated on drift')
            run('UPDATE items SET '+field+'='+field+'-1 WHERE id=623414;')
        run('CREATE TRIGGER fixture_trigger BEFORE UPDATE ON items FOR EACH ROW SET NEW.hp=0;')
        run(forward,True)
        require(read()==original,'trigger bypass')
        meta['isolated_mariadb']=dict(version='10.11.19',forward=True,inverse=True,replay_rejected=True,
            drift=['hp','deity','augslot1type','heroic_str','trigger'],unchanged_normal=944,columns=len(cols))
        print(meta['isolated_mariadb'])
        report.write_bytes((json.dumps(meta,indent=2)+'\n').encode())
    finally:
        subprocess.run(['docker','stop',cid],check=True,stdout=subprocess.DEVNULL)

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
