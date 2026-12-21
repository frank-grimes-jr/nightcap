"""Rehearse the production SQL on an isolated disposable MariaDB without network."""
from cultural_access import *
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
            require(result.returncode and b'ERROR 1644' in result.stderr and b'Cultural access' in result.stderr,result.stderr[-512:])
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
        expected={}
        for name,t in data.items():
            if name=='items':
                expected[name]=run(query(t).replace(chr(96)+'augslot3type'+chr(96),
                    'IF(id IN ('+','.join(info['chests'])+'),22,augslot3type)')+' FROM items ORDER BY id;')
            else:
                rows=t['rows']+info['recipes' if name==RECIPE else 'entries']
                expected[name]=sorted(rows)
        run(forward)
        for name,t in data.items():
            cur=run(query(t)+' FROM '+name+' ORDER BY id;')
            if name=='items':
                require(cur==expected[name],'unexpected item diff')
            else:
                require([json.loads(v) for v in cur.splitlines()]==expected[name],name+' diff')
        after=state()
        run(forward,True)
        require(state()==after,'replay changed state')
        run('UPDATE tradeskill_recipe_entries SET componentcount=2 WHERE id=260000;')
        drift=state()
        run(rollback,True)
        require(state()==drift,'inverse drift mutation')
        run('UPDATE tradeskill_recipe_entries SET componentcount=1 WHERE id=260000;')
        run(rollback)
        require(state()==initial,'inverse')
        run(rollback,True)
        for q,undo in [
            ('UPDATE items SET augslot3type=21 WHERE id=623887','UPDATE items SET augslot3type=0 WHERE id=623887'),
            ('UPDATE items SET hp=hp+1 WHERE id=624367','UPDATE items SET hp=hp-1 WHERE id=624367'),
            ('INSERT INTO tradeskill_recipe(id,name) VALUES (31500,"other")','DELETE FROM tradeskill_recipe WHERE id=31500'),
            ('INSERT INTO tradeskill_recipe_entries(id,recipe_id) VALUES (260000,5415)','DELETE FROM tradeskill_recipe_entries WHERE id=260000'),
            ('CREATE TRIGGER dummy BEFORE INSERT ON tradeskill_recipe FOR EACH ROW SET NEW.trivial=1','DROP TRIGGER dummy')]:
            run(q+';')
            drift=state()
            run(forward,True)
            require(state()==drift,'failed guard mutated data')
            run(undo+';')
        require(state()==initial,'restoration')
        # Cause a failure after both sets of inserts and confirm transactional rollback.
        late=forward.replace('SET i.augslot3type=22','SET i.augslot3type=21')
        require(late!=forward,'fault not injected')
        run(late,True)
        require(state()==initial,'failed transaction leaked changes')
        report=dict(version=version,inputs={k:len(t['rows']) for k,t in data.items()},
            before=initial,after=after,restored=state(),item_columns=len(data['items']['columns']),
            exact_diff=True,replay_rejected=True,rollback_rejected_on_drift=True,
            negative=['socket','hp','recipe collision','entry collision','trigger','late transaction mismatch'],
            forward_sha256=digest(forward.encode()),rollback_sha256=digest(rollback.encode()))
        dump(DOC/'rehearsal.json',report)
        print('Exact postimage and restoration verified')
    finally:
        sp.run(['docker','stop',cid],check=True,stdout=sp.DEVNULL)


if __name__=='__main__':
    rehearse(sys.argv[1])
