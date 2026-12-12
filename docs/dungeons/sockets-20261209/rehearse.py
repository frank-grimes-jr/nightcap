"""Use one connection-private temporary clone, never an UPDATE against PEQ items."""
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tools'))
from socket_policy import plan, statement

rows = plan()
forward, rollback = [statement(rows,reverse).replace('items i JOIN','nc_test_items i JOIN') for reverse in (False,True)]
assert 'UPDATE items' not in forward+rollback
init = """CREATE TEMPORARY TABLE nc_test_items ENGINE=InnoDB AS
SELECT *
FROM items WHERE id BETWEEN 960000 AND 960425 OR id BETWEEN 961010 AND 961012 OR id BETWEEN 961030 AND 961032;
ALTER TABLE nc_test_items ADD PRIMARY KEY(id);
"""
check="SELECT id,augslot1type,augslot1visible,augslot2type,augslot2visible,augslot3type,augslot3visible,icon,material,idfile,hp,mana FROM nc_test_items ORDER BY id;\n"
command=['docker','exec','-i','akk-stack-mariadb-1','mariadb','--defaults-extra-file=/run/local-secrets/client.cnf','-BN','peq']
def execute(sql):
    return subprocess.run(command,input=init+sql,text=True,capture_output=True)
result=execute(check+forward+check+forward+check+rollback+check)
assert result.returncode==0,result.stderr[-900:]
data=result.stdout.splitlines()
assert len(data)==432*4
a,b,c,d=(data[i:i+432] for i in range(0,len(data),432))
assert a==d and b==c and sum(x!=y for x,y in zip(a,b))==390
for x,y in zip(a,b):
    assert x.split('\t')[7:]==y.split('\t')[7:]
for drift in ('DELETE FROM nc_test_items WHERE id=961031;', 'UPDATE nc_test_items SET augslot4type=1 WHERE id=961031;',
              'UPDATE nc_test_items SET augslot1type=7,augslot1visible=1,augslot2type=21,augslot2visible=1,augslot3type=22,augslot3visible=1 WHERE id=960229;'):
    failed=execute(drift+'\n'+forward)
    assert failed.returncode and 'preimage drift' in failed.stderr,failed.stderr[-500:]
print('PASS 432 rows, 390 changes, exact replay and inverse, missing/drift/partial refused')
