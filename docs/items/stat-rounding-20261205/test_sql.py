"""Disposable MariaDB integration tests; synthetic gear only, no live DB access."""
import sys,subprocess,json,time,uuid,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'tools'))
import item_stat_rounding as policy
from rounded_item_migration import generate
from thj_item_migration import row_hash
IMAGE='7f22313fc130';NAME='nightcap-rounding-test-'+uuid.uuid4().hex[:10]
def command(*a,data=None,check=True):return subprocess.run(['docker',*a],input=data,capture_output=True,check=check)
def sql(text,fail=False):
 p=command('exec','-i',NAME,'mariadb','-uroot','--batch','--raw','-N','peq',data=text.encode(),check=False)
 assert (p.returncode!=0)==fail,p.stderr.decode()[-1200:]
 return p.stdout.decode().strip()
def main():
 command('run','-d','--pull','never','--name',NAME,'--label','nightcap.rounding.synthetic=true','--network','none','--tmpfs','/var/lib/mysql:rw,size=512m','-e','MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1','-e','MARIADB_DATABASE=peq',IMAGE,'--innodb-buffer-pool-size=32M','--innodb-log-file-size=16M')
 tests=[]
 try:
  for _ in range(60):
   if command('exec',NAME,'mariadb','-uroot','peq','-e','SELECT 1',check=False).returncode==0:break
   time.sleep(1)
  else:raise AssertionError('Fixture did not start')
  base=dict.fromkeys(policy.FIELDS,7);base.update(id=960404,Name='Synthetic',itemclass=0,slots=2,augtype=0,damage=13,delay=27,haste=13,focuseffect=123)
  rows=[base,dict(base,id=960405,Name='SyntheticTwo',astr=127,asta=-7,heroic_str=0)]
  columns=sorted(base);defs=','.join('`'+c+'` '+('VARCHAR(100)' if c=='Name' else 'TINYINT' if c in policy.PRIMARY else 'INT') for c in columns)
  sql('CREATE TABLE items ('+defs+',PRIMARY KEY(id)) ENGINE=InnoDB;')
  def reset():
   sql('DELETE FROM items; INSERT INTO items VALUES '+','.join('('+','.join("'"+str(r[c])+"'" if c=='Name' else str(r[c]) for c in columns)+')' for r in rows)+';')
  captured=[dict(r,before_hash=row_hash(r,columns),after_hash=row_hash(policy.apply(r),columns)) for r in rows]
  cap=dict(columns=columns,items=captured);forward=generate(cap);rollback=generate(cap,True)
  reset();old=sql('SELECT * FROM items ORDER BY id;');sql(forward);new=sql('SELECT * FROM items ORDER BY id;');assert new!=old;tests.append('forward')
  sql(forward);assert sql('SELECT * FROM items ORDER BY id;')==new;tests.append('idempotent')
  assert sql('SELECT damage,delay,haste,focuseffect FROM items WHERE id=960404;')=='13\t27\t13\t123';tests.append('protected fields')
  assert sql('SELECT astr,asta,heroic_str FROM items WHERE id=960405;')=='127\t-7\t0';tests.append('signed bounds and zero/negative')
  sql(rollback);assert sql('SELECT * FROM items ORDER BY id;')==old;tests.append('rollback')
  sql(rollback);assert sql('SELECT * FROM items ORDER BY id;')==old;tests.append('rollback idempotent')
  sql('UPDATE items SET focuseffect=999 WHERE id=960405;');drift=sql('SELECT * FROM items ORDER BY id;');sql(forward,fail=True);assert sql('SELECT * FROM items ORDER BY id;')==drift;tests.append('late untouched-field drift atomic refusal')
  reset();sql('DELETE FROM items WHERE id=960405;');missing=sql('SELECT * FROM items ORDER BY id;');sql(forward,fail=True);assert sql('SELECT * FROM items ORDER BY id;')==missing;tests.append('missing row atomic refusal')
  reset();bad=dict(cap,items=[dict(captured[0],after_hash='0'*64),captured[1]]);sql(generate(bad),fail=True);assert sql('SELECT * FROM items ORDER BY id;')==old;tests.append('post-write mismatch rolls back all')
  reset();sql('ALTER TABLE items ADD CONSTRAINT reject_rounding CHECK (id<>960405 OR hp=7);');sql(forward,fail=True);assert sql('SELECT * FROM items ORDER BY id;')==old;tests.append('late engine constraint atomic rollback')
  result=dict(result='PASS',cases=tests,fixture='synthetic networkless MariaDB',image=IMAGE)
  (Path(__file__).parent/'sql-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
 finally:
  d=json.loads(command('inspect',NAME).stdout)[0];assert d['Config']['Labels']['nightcap.rounding.synthetic']=='true' and d['HostConfig']['NetworkMode']=='none'
  command('rm','-f',d['Id'])
if __name__=='__main__':main()
