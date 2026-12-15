from setup import *
from combat import records
o=a/'pass2';o.mkdir(exist_ok=True)
s=(a/'gear.py').read_text(encoding='utf-8-sig')
s=s.replace('cases={}',"""for (table,k,name),changes in records().items():
 if table=='items' and k>=600000 and k-600000 in items:
  for col,(old,new) in changes.items():
   if col in items[k-600000]:
    assert items[k-600000][col]==old
    items[k-600000][col]=new
cases={}""").replace("(a/'pool.json')","(o/'pool.json')")
exec(s)
prev=json.load(open(a/'pool.json'))
for i in [7,12,13]:
 assert prev['cases'][f'{i}-0']==cases[f'{i}-0']
for k,v in cases.items():
 if k.startswith('7'):print(k,[x['id'] for x in v['builds'][0]['equipment']])
put(b,t+'/pool.json',(o/'pool.json').read_bytes())
assert go('sh','-ec','cmp shared/spells before1214/shared/spells; ! cmp -s shared/items before1214/shared/items')==b''
print(go('sh','-c','set -e; python3 runner.py 3 >r1.log 2>&1;python3 extra.py >r2.log 2>&1;python3 contrast.py primary >r3.log 2>&1;python3 tenacity.py active >r4.log 2>&1;python3 final.py >r5.log;head -2 r5.log'))
