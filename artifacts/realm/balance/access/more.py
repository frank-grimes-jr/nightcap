from setup import *
o=a/'access'
import copy
p=json.loads((o/'matched.json').read_text())
n=json.loads((o/'nocleric.json').read_text())
z={k:v for k,v in {**p,**n}.items() if k.endswith('1') and k!='palshm1'}
for key in ['dotless','nobane','banecan']:
 x=copy.deepcopy(p['canni2'])
 x['encounter'].update(secondary=1590 if key=='banecan' else 0,can=0 if key=='dotless' else 754)
 z[key+'2']=x
s=go('cat','runmatch.py').decode().replace('matched.json','freshplans.json').replace('matchedruns','moretests').replace("'matched'+name","'more'+name")
s=s[:s.index('def batch')]+"""def batch(keys):
 for k in keys:
  for seed in (range(4,11) if k.endswith('1') else range(1,4)):
   for boss in ([108509] if k.endswith('1') else [108509,108512,108517,108511,108513,108510]):
    if not call(k,boss,seed):return
groups={}
for k,v in cases.items():groups.setdefault(v['builds'][0]['test_character_id'],[]).append(k)
with cf.ThreadPoolExecutor(6) as ex:list(ex.map(batch,groups.values()))
"""
put(b,t+'/freshplans.json',json.dumps(z).encode())
put(b,t+'/moretests.py',s.encode())
print(go('sh','-ec','python3 moretests.py >moretests.log 2>&1;python3 metrics.py moretests').decode())
(o/'moretests.csv').write_bytes(go('cat','moretests.csv'))
