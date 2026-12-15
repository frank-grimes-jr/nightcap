from setup import *
import copy
o=a/'access';p=json.loads((o/'matched.json').read_text())
new={}
for key in ['monk','tap','wiz','canni']:
 for mode in ['cutlass','first','base']:
  x=copy.deepcopy(p[key+'1'])
  main=next(e for e in x['builds'][0]['equipment'] if e['slot']==13)
  if mode!='base':main['id']=605638 if mode=='cutlass' else 624608
  new[key+mode]=x
put(b,t+'/bridge.json',json.dumps(new).encode())
s=go('cat','runmatch.py').decode().replace('matched.json','bridge.json').replace('matchedruns','bridge').replace("'matched'+name","'bridge'+name")
s=s[:s.index('def batch')]+"""def batch(keys):
 for k in keys:
  for seed in range(1,6):
   for boss in ([108510] if k.endswith('cutlass') else [108511,108513,108510]):
    if not call(k,boss,seed):return
groups={}
for k,v in cases.items():groups.setdefault(v['builds'][0]['test_character_id'],[]).append(k)
with cf.ThreadPoolExecutor(4) as ex:list(ex.map(batch,groups.values()))
"""
put(b,t+'/bridge.py',s.encode())
print(go('sh','-ec','python3 bridge.py >bridge.log 2>&1;python3 metrics.py bridge').decode())
(o/'bridge.csv').write_bytes(go('cat','bridge.csv'))
