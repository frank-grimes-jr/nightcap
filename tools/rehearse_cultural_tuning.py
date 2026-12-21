"""Rehearse the production SQL on an isolated disposable MariaDB without network."""
from cultural_tuning import *
import subprocess as sp
import time
import uuid

IMAGE='mariadb@sha256:7f22313fc130a377a44999965bcb0a08dd5b21e8502824c1b864f792f9bc66ab'


def scalar(v):
    if isinstance(v, str):
        return "CONVERT(X'"+v.encode().hex()+"' USING utf8mb4)"
    return 'NULL' if v is None else str(v)


def query(t):
    return 'SELECT JSON_ARRAY('+','.join(''+chr(96)+i+chr(96) for i in t['columns'])+')'


def rehearse(fixture):
    data=snapshot(fixture)
    info=plan(fixture)
    require(info==json.loads((DOC/'plan.json').read_bytes()),'plan')
    forward,rollback=[(DOC/(f+'.sql')).read_text() for f in ['forward','rollback']]
    require(forward==migration(info) and rollback==migration(info,True),'script drift')
    cmd=['docker','run','-d','--rm','--pull=never','--network=none','--tmpfs','/var/lib/mysql:rw,size=1g',
        '-e','MARIADB_DATABASE=fixture','-e','MARIADB_RANDOM_ROOT_PASSWORD=1',
        '-e','MARIADB_USER=fixture','-e','MARIADB_PASSWORD='+uuid.uuid4().hex,IMAGE,'--skip-networking']
    cid=sp.check_output(cmd,text=True).strip()
    cli=['docker','exec','-i',cid,'sh','-c','MYSQL_PWD="$MARIADB_PASSWORD" exec mariadb -ufixture -BN --raw --default-character-set=utf8mb4 fixture']
    def run(sql,fail=False):
        result=sp.run(cli,input=sql.encode(),capture_output=True,timeout=160)
        if fail:
            require(result.returncode and b'ERROR 1644' in result.stderr and b'Cultural tuning' in result.stderr,result.stderr[-512:])
        elif result.returncode:
            raise ValueError(result.stderr[-512:])
        return result.stdout
    def state():
        return {k:digest(run(query(t)+' FROM '+k+' ORDER BY id;')) for k,t in data.items()}
    try:
        for _ in range(100):
            if sp.check_output(['docker','exec',cid,'cat','/proc/1/comm']).strip()==b'mariadbd' and sp.run(cli,input=b'SELECT 1;',capture_output=True).returncode==0:
                break
            time.sleep(1)
        version=run('SELECT VERSION();').decode().strip()
        require(version.startswith('10.11.19'),version)
        for name,t in data.items():
            require(t['ddl'].startswith('CREATE TABLE '+chr(96)+name+chr(96)) and 'ENGINE=InnoDB' in t['ddl'],'fixture ddl')
            run(t['ddl']+';')
            sql=[]
            for j in range(0,len(t['rows']),500):
                rows=','.join('('+','.join(map(scalar,r))+')' for r in t['rows'][j:j+500])
                sql.append('INSERT INTO '+name+' VALUES '+rows+';')
            run('\n'.join(sql))
            print(name,len(t['rows']),flush=True)
        initial=state()

        expected={name:t['rows'] for name,t in data.items()}
        expected['items']=[r[:] for r in expected['items']]
        cols=data['items']['columns']
        for r in expected['items']:
            edit=info['changes'].get(str(r[0]))
            if edit:
                for key,new in edit['after'].items():
                    require(key in FIELDS and r[cols.index(key)]==edit['before'][key],'preimage')
                    r[cols.index(key)]=new
        run(forward)
        after=state()
        for name,t in data.items():
            actual=[json.loads(row) for row in run(query(t)+' FROM '+name+' ORDER BY id;').splitlines()]
            require(actual==expected[name],name+' postimage')
        require(initial['items']!=after['items'],'missing edits')
        run(forward,True)
        require(state()==after,'replay')
        k=next(iter(info['changes']))
        run('UPDATE items SET hp=hp+1 WHERE id='+k+';')
        drift=state()
        run(rollback,True)
        require(state()==drift,'rollback ignored drift')
        run('UPDATE items SET hp=hp-1 WHERE id='+k+';')
        run(rollback)
        require(state()==initial,'inverse')
        run(rollback,True)
        for query1,undo in [
            ('UPDATE items SET weight=weight+1 WHERE id='+k,'UPDATE items SET weight=weight-1 WHERE id='+k),
            ('UPDATE items SET hp=hp+1 WHERE id='+k,'UPDATE items SET hp=hp-1 WHERE id='+k),
            ('UPDATE items SET id=1014799 WHERE id='+k,'UPDATE items SET id='+k+' WHERE id=1014799'),
            ('CREATE TRIGGER dummy BEFORE UPDATE ON items FOR EACH ROW SET NEW.hp=1','DROP TRIGGER dummy')]:
            run(query1+';')
            drift=state()
            run(forward,True)
            require(state()==drift,'guard mutated data')
            run(undo+';')
        require(state()==initial,'reset')
        late=forward.replace('i.hp=s.new_hp,','i.hp=s.new_hp+1,')
        require(late!=forward,'fault missing')
        run(late,True)
        require(state()==initial,'partial update')
        report=dict(version=version,inputs={k:len(t['rows']) for k,t in data.items()},
            before=initial,after=after,restored=state(),item_columns=len(cols),changed=len(info['changes']),
            exact_diff=True,replay_rejected=True,rollback_rejected_on_drift=True,
            negative=['weight','hp','missing ID','trigger','late transaction mismatch'],
            forward_sha256=digest(forward.encode()),rollback_sha256=digest(rollback.encode()))
        dump(DOC/'rehearsal.json',report)
        print('Exact postimage and restoration verified',report['changed'])
    finally:
        sp.run(['docker','stop',cid],check=True,stdout=sp.DEVNULL)


if __name__=='__main__':
    rehearse(sys.argv[1])
