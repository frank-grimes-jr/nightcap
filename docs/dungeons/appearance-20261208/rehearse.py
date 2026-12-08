"""Use one connection-private temporary clone, never an UPDATE against PEQ items."""
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tools'))
from appearance import plan, statement

rows = plan()
forward, rollback = [statement(rows,reverse).replace('items i JOIN','nc_test_items i JOIN') for reverse in (False,True)]
assert 'UPDATE items' not in forward+rollback
init = """CREATE TEMPORARY TABLE nc_test_items ENGINE=InnoDB AS
SELECT id,Name,slots,itemtype,icon,material,idfile,herosforgemodel,elitematerial,color,hp,mana
FROM items WHERE id BETWEEN 960000 AND 960425 OR id IN (961011,961031);
ALTER TABLE nc_test_items ADD PRIMARY KEY(id);
"""
check="SELECT id,icon,material,idfile,hp,mana FROM nc_test_items ORDER BY id;\n"
command=['docker','exec','-i','akk-stack-mariadb-1','mariadb','--defaults-extra-file=/run/local-secrets/client.cnf','-BN','peq']
def execute(sql):
    return subprocess.run(command,input=init+sql,text=True,capture_output=True)
result=execute(check+forward+check+forward+check+rollback+check)
assert result.returncode==0,result.stderr[-900:]
data=result.stdout.splitlines()
assert len(data)==428*4
a,b,c,d=(data[i:i+428] for i in range(0,len(data),428))
assert a==d and b==c and sum(x!=y for x,y in zip(a,b))==228
for x,y in zip(a,b):
    assert x.split('\t')[4:]==y.split('\t')[4:]
for drift in ('DELETE FROM nc_test_items WHERE id=961031;', 'UPDATE nc_test_items SET icon=1 WHERE id=961031;',
              'UPDATE nc_test_items SET icon=2126,material=3 WHERE id=960229;'):
    failed=execute(drift+'\n'+forward)
    assert failed.returncode and 'preimage drift' in failed.stderr,failed.stderr[-500:]
print('PASS 428 rows, 228 changes, exact replay and inverse, missing/drift/partial refused')
