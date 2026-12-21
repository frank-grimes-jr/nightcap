"""Exercise generated SQL in a disposable local MariaDB database, never PEQ."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import time
import uuid
from cultural_armor_migration import migration, TABLES


def literal(value):
    if value is None:
        return 'NULL'
    if isinstance(value, str):
        return "CONVERT(0x"+value.encode().hex()+" USING utf8mb4)" if value else "''"
    if type(value) in (int, float):
        return str(value)
    raise ValueError('Unsupported captured value')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot',type=Path)
    parser.add_argument('--report',type=Path,required=True)
    args=parser.parse_args()
    snapshot=json.loads(args.snapshot.read_text(encoding='utf-8'))
    catalog=json.loads(Path('docs/items/cultural-armor-catalog.json').read_text(encoding='utf-8'))
    forward,inverse=migration(snapshot,catalog),migration(snapshot,catalog,True)
    db='nc_cultural_test_'+uuid.uuid4().hex[:12]
    assert re.fullmatch('nc_cultural_test_[0-9a-f]{12}',db)
    # Disposable MariaDB 10.11.19. No PEQ connection, port, bind mount or persisted data.
    image='mariadb@sha256:7f22313fc130a377a44999965bcb0a08dd5b21e8502824c1b864f792f9bc66ab'
    container=subprocess.check_output(['docker','run','--rm','-d','--pull=never','--network=none',
        '--name',db,'--tmpfs','/var/lib/mysql:rw,size=768m','-e','MARIADB_RANDOM_ROOT_PASSWORD=1',
        '-e','MARIADB_DATABASE='+db,'-e','MARIADB_USER=fixture','-e','MARIADB_PASSWORD='+uuid.uuid4().hex,
        image,'--skip-networking'],text=True).strip()
    assert re.fullmatch('[0-9a-f]{64}',container)
    command=['docker','exec','-i',container,'sh','-c',
        'MYSQL_PWD="$MARIADB_PASSWORD" exec mariadb -ufixture --batch --raw --skip-column-names --default-character-set=utf8mb4']
    def sql(text,fail=False):
        result=subprocess.run(command,input=text,text=True,capture_output=True,timeout=180)
        if fail:
            if not result.returncode or 'cultural' not in result.stderr.lower():
                raise AssertionError('Expected guarded rejection: '+result.stderr[-1000:])
        elif result.returncode:
            raise RuntimeError(result.stderr[-1500:])
        return result.stdout
    def run(text,fail=False):
        return sql('USE `'+db+'`;\n'+text,fail)
    def digest():
        queries=['SET SESSION group_concat_max_len=16777216;']
        for key,table in TABLES.items():
            fields=','.join('`'+c+'`' for c in snapshot['columns'][key])
            queries.append('SELECT COUNT(*),SHA2(GROUP_CONCAT(SHA2(JSON_ARRAY('+fields+'),256) ORDER BY id SEPARATOR \'\'),256) FROM '+table+';')
        return run('\n'.join(queries))
    def verify_outputs(quality):
        # Compare the actual recipe lookup rows for *all* successes and
        # failures, including hammers that are both inputs and outputs.
        approved={r['entry_id']:r[quality+'_item_id'] for r in catalog}
        assert len(approved)==1041 and len(set(approved.values()))==944
        rows=run('SELECT id,recipe_id,item_id,successcount,failcount FROM tradeskill_recipe_entries '
                 'WHERE successcount>0 OR failcount>0 ORDER BY id;')
        actual=[tuple(map(int,line.split())) for line in rows.splitlines()]
        expected=[(r['id'],r['recipe_id'],approved.get(r['id'],r['item_id']),r['successcount'],r['failcount'])
                  for r in snapshot['entry'] if r['successcount'] or r['failcount']]
        assert actual==sorted(expected)
        girdle=623414 if quality=='ascended' else 23414
        assert [row[2:] for row in actual if row[1]==27826]==[(10489,1,1),(girdle,1,0)]
        cases.append(quality+' rewards, failures and returned tools match, including Mithaniel Marr girdle')
    cases=[]
    try:
        for _ in range(90):
            # Check the final daemon over its socket. TCP is disabled, and
            # the image briefly starts an initialization daemon as a child.
            if (subprocess.check_output(['docker','exec',container,'cat','/proc/1/comm']).strip()==b'mariadbd'
                    and subprocess.run(command,input='SELECT 1;',text=True,capture_output=True).returncode==0):
                break
            time.sleep(1)
        else:
            raise RuntimeError('Isolated MariaDB readiness timeout')
        assert '10.11.19' in run('SELECT VERSION();')
        setup=[]
        for key,table in TABLES.items():
            definitions=[]
            for c in snapshot['column_types'][key]:
                if not re.fullmatch(r'[a-z]+(?:\(\d+\))?(?: unsigned)?',c['type']):
                    raise ValueError('Unsupported fixture type')
                definitions.append('`'+c['name']+'` '+c['type']+' NULL')
            setup.append('CREATE TABLE '+table+' ('+','.join(definitions)+', PRIMARY KEY(id)) ENGINE=InnoDB;')
            columns=snapshot['columns'][key]
            values=['('+','.join(literal(r[c]) for c in columns)+')' for r in snapshot[key]]
            for start in range(0,len(values),100):
                setup.append('INSERT INTO '+table+' VALUES '+','.join(values[start:start+100])+';')
        setup.append('CREATE TABLE task_activities (taskid INT,activityid INT,item_id_list TEXT,item_list TEXT) ENGINE=InnoDB;')
        for start in range(0,len(snapshot['task']),200):
            setup.append('INSERT INTO task_activities VALUES '+','.join(
                '('+','.join(literal(r[c]) for c in ('taskid','activityid','item_id_list','item_list'))+')'
                for r in snapshot['task'][start:start+200])+';')
        run('\n'.join(setup))
        original=digest()
        verify_outputs('base')
        run(forward)
        verify_outputs('ascended')
        after=digest()
        assert after != original
        assert after.splitlines()[0] == original.splitlines()[0]
        assert after.splitlines()[2] == original.splitlines()[2]
        cases.append('full-catalog forward: only output entries changed')
        run(forward,True)
        assert digest()==after
        run('DROP PROCEDURE IF EXISTS nightcap_cultural_armor_migrate;')
        cases.append('duplicate forward rejected without mutation')
        run(inverse)
        verify_outputs('base')
        assert digest()==original
        cases.append('inverse restores every captured row exactly')
        row=catalog[0]; eid,rid,bid=row['entry_id'],row['recipe_id'],row['base_item_id']
        checks=[
            ('recipe drift',f'UPDATE tradeskill_recipe SET trivial=trivial+1 WHERE id={rid};',f'UPDATE tradeskill_recipe SET trivial=trivial-1 WHERE id={rid};'),
            ('output count drift',f'UPDATE tradeskill_recipe_entries SET successcount=successcount+1 WHERE id={eid};',f'UPDATE tradeskill_recipe_entries SET successcount=successcount-1 WHERE id={eid};'),
            ('unowned item stat drift',f'UPDATE items SET ac=ac+1 WHERE id={bid};',f'UPDATE items SET ac=ac-1 WHERE id={bid};'),
            ('recipe membership drift',f'INSERT INTO tradeskill_recipe_entries VALUES (2147000000,{rid},1,0,0,1,0,0);','DELETE FROM tradeskill_recipe_entries WHERE id=2147000000;'),
            ('new external component dependency',f'INSERT INTO tradeskill_recipe_entries VALUES (2147000000,2147000000,{bid},0,0,1,0,0);','DELETE FROM tradeskill_recipe_entries WHERE id=2147000000;'),
            ('new task dependency',f"INSERT INTO task_activities VALUES (2147000000,0,'{bid}','');",'DELETE FROM task_activities WHERE taskid=2147000000;'),
            ('schema drift','ALTER TABLE items ADD unreviewed INT NULL;','ALTER TABLE items DROP unreviewed;'),
            ('trigger rejection','CREATE TRIGGER bad_cultural BEFORE UPDATE ON tradeskill_recipe_entries FOR EACH ROW SET NEW.successcount=1;','DROP TRIGGER bad_cultural;'),
        ]
        for label,tamper,restore in checks:
            run(tamper)
            before=digest()
            run(forward,True)
            assert digest()==before,label+' changed rows on rejection'
            run('DROP PROCEDURE IF EXISTS nightcap_cultural_armor_migrate;\n'+restore)
            assert digest()==original,label+' fixture restore failed'
            cases.append(label+' rejected atomically')
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_text(json.dumps(dict(passed=True,cases=cases,recipes=len(snapshot['recipe']),entries=len(snapshot['entry']),items=len(snapshot['item']),production_changed=False),indent=2)+'\n')
        print(json.dumps(dict(passed=True,cases=len(cases),report=str(args.report))))
    finally:
        subprocess.run(['docker','stop',container],check=True)


if __name__=='__main__':
    main()
