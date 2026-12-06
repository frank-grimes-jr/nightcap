"""Explicit opt-in disposable networkless MariaDB test; never connects to live DB."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time
import uuid

import correction_sql as migration


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--run-disposable',action='store_true',required=True)
    parser.add_argument('--image',default='7f22313fc130')
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists():raise ValueError('Evidence output already exists')
    name='nightcap-scope-correction-test-'+uuid.uuid4().hex[:12]
    def command(*argv,data=None,check=True):
        return subprocess.run(['docker',*argv],input=data,capture_output=True,check=check,timeout=120)
    def sql(text,fail=False):
        p=command('exec','-i',name,'mariadb','-uroot','--batch','--raw','-N','peq',data=text.encode(),check=False)
        assert (p.returncode!=0)==fail,p.stderr.decode()[-1600:]
        return p.stdout.decode().strip()
    command('run','-d','--pull','never','--name',name,'--label','nightcap.scope.synthetic=true',
            '--network','none','--tmpfs','/var/lib/mysql:rw,size=512m',
            '-e','MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1','-e','MARIADB_DATABASE=peq',args.image,
            '--innodb-buffer-pool-size=32M','--innodb-log-file-size=16M')
    cases=[]
    try:
        for _ in range(60):
            if command('exec',name,'mariadb','-uroot','peq','-e','SELECT 1',check=False).returncode==0:break
            time.sleep(1)
        else:raise AssertionError('Synthetic fixture failed to start')
        fields=migration.FIELDS
        columns=sorted(['id','Name','focus','damage','delay','nullable','float_value',*fields])
        definitions={'id':'INT PRIMARY KEY','Name':'VARCHAR(100)','focus':'INT','damage':'INT','delay':'INT',
                     'nullable':'VARCHAR(100) NULL','float_value':'FLOAT'}
        definitions.update({f:'INT NOT NULL' for f in fields})
        sql('CREATE TABLE items ('+','.join('`'+c+'` '+definitions[c] for c in columns)+') ENGINE=InnoDB;')
        before={f:10 for f in fields};before.update(astr=127,asta=-7,heroic_str=0)
        after=dict(before,ac=7,hp=15,mana=15,healamt=15,spelldmg=15)
        def reset():
            rows=[]
            for ident in (101,102):
                values=dict(before,id=ident,Name="'Synthetic | quote '' and UTF8 café'",focus=123,damage=13,delay=27,
                            nullable='NULL',float_value='0.10000000149011612')
                rows.append('('+','.join(str(values[c]) for c in columns)+')')
            sql('DELETE FROM items;INSERT INTO items VALUES '+','.join(rows)+';')
        reset()
        hashes=sql('SELECT id,'+migration.fingerprint(columns)+' FROM items i ORDER BY id;').splitlines()
        plan={'columns':columns,'items':[dict(id=int(line.split('\t')[0]),before_hash=line.split('\t')[1],
                  before=before.copy(),after=after.copy()) for line in hashes]}
        query=migration.projection_sql(plan)
        proof=migration.bind_projection(plan,sql(query),projection_sha256=hashlib.sha256(query.encode()).hexdigest())
        forward=migration.generate(plan,proof);inverse=migration.generate(plan,proof,reverse=True)
        old=sql('SELECT * FROM items ORDER BY id;')
        sql(forward);new=sql('SELECT * FROM items ORDER BY id;');assert new!=old;cases.append('projected full-row target and forward')
        sql(forward);assert sql('SELECT * FROM items ORDER BY id;')==new;cases.append('forward replay')
        assert sql('SELECT astr,asta,heroic_str,damage,delay,focus,nullable,float_value FROM items WHERE id=101;')=='127\t-7\t0\t13\t27\t123\tNULL\t0.1'
        cases.append('negative zero int8 boundary FLOAT NULL and protected fields')
        sql(inverse);assert sql('SELECT * FROM items ORDER BY id;')==old;cases.append('full-row inverse')
        sql(inverse);assert sql('SELECT * FROM items ORDER BY id;')==old;cases.append('inverse replay')
        sql('UPDATE items SET focus=999 WHERE id=102;');drift=sql('SELECT * FROM items ORDER BY id;')
        sql(forward,fail=True);assert sql('SELECT * FROM items ORDER BY id;')==drift;cases.append('late protected drift atomic refusal')
        reset();sql('DELETE FROM items WHERE id=102;');missing=sql('SELECT * FROM items ORDER BY id;')
        sql(forward,fail=True);assert sql('SELECT * FROM items ORDER BY id;')==missing;cases.append('missing identity atomic refusal')
        reset();bad=json.loads(json.dumps(proof));bad['items'][-1]['after_hash']='0'*64
        sql(migration.generate(plan,bad),fail=True);assert sql('SELECT * FROM items ORDER BY id;')==old
        cases.append('late full-row postflight failure rolls back every target')
        sql('ALTER TABLE items ADD CONSTRAINT reject_second CHECK (id<>102 OR hp=10);')
        sql(forward,fail=True);assert sql('SELECT * FROM items ORDER BY id;')==old
        cases.append('late constraint failure rolls back every target')
        sql('ALTER TABLE items DROP CONSTRAINT reject_second;ALTER TABLE items ADD untouched INT;')
        changed=sql('SELECT * FROM items ORDER BY id;');sql(forward,fail=True)
        assert sql('SELECT * FROM items ORDER BY id;')==changed;cases.append('schema drift refusal')
        result={'result':'PASS','cases':cases,'image':args.image,'fixture':'synthetic networkless MariaDB',
                'generator_sha256':hashlib.sha256(Path(migration.__file__).read_bytes()).hexdigest(),
                'harness_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
        with args.output.open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.write('\n')
        print(json.dumps(result))
    finally:
        state=json.loads(command('inspect',name).stdout)[0]
        assert state['Name']=='/'+name and state['Config']['Labels']['nightcap.scope.synthetic']=='true'
        assert state['HostConfig']['NetworkMode']=='none' and not state['HostConfig']['Binds']
        command('rm','-f',state['Id'])


if __name__=='__main__':main()
