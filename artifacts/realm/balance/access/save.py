from setup import *
import copy
o=a/'access';p=json.loads((o/'matched.json').read_text())
new={}
for key in ['canni0','canni1','palshm1']:
 x=copy.deepcopy(p[key]);x['encounter']['secondary']=0;new[key.replace('canni','save').replace('palshm','psave')]=x
put(b,t+'/saveplans.json',json.dumps(new).encode())
s=go('cat','runmatch.py').decode().replace('matched.json','saveplans.json').replace('matchedruns','savetests').replace("'matched'+name","'saving'+name")
s=s[:s.index('def batch')]+"""def batch(keys):
 for k in keys:
  for seed in range(1,11):
   for boss in ([108509,108512,108517,108511,108513,108510] if seed<=3 else [108509]):
    if not call(k,boss,seed):return
groups={}
for k,v in cases.items():groups.setdefault(v['builds'][0]['test_character_id'],[]).append(k)
with cf.ThreadPoolExecutor(2) as ex:list(ex.map(batch,groups.values()))
"""
put(b,t+'/savetests.py',s.encode())
print(go('sh','-ec','until [ $(find bridge -name "*.json"|wc -l) -eq 140 ];do if grep -q "failed" bridge.log;then exit 1;fi;sleep 3;done;python3 savetests.py >savetests.log 2>&1;python3 metrics.py savetests').decode())
(o/'savetests.csv').write_bytes(go('cat','savetests.csv'))
