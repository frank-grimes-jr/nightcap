from setup import *
import copy
o=a/'access'
cases=json.loads((o/'cases.json').read_text())
pool=json.loads(go('cat','pool.json'))['cases']
new={}
ids=[601549,611585,604887,662035]+[v['id'] for k in ['7-1','7-2','12-1','12-2'] for v in pool[k]['builds'][0]['equipment']]
masks={int(k):int(v) for k,v in (r.split() for r in query('select id,classes from items where id in ('+','.join(map(str,ids))+')').splitlines())}
for key,x in cases.items():
 u=x['builds'][0]
 i=u['classes'][2]
 stage=key[-1]
 mask=sum(1<<(cl-1) for cl in u['classes'])
 eq=copy.deepcopy(pool[f'{7 if i==7 else 12}-{stage}']['builds'][0]['equipment'])
 for it in eq:
  if not masks[it['id']]&mask:
   print(key,it['id'],it['slot'])
   it['id']={604917:604887,605638:662035,609206:611585}[it['id']]
 u['equipment']=eq
 if u['classes'][0]!=1:
  u['aa_rank_ids']+=list(range(359,362))+list(range(37,62))+list(range(362,387))+list(range(661,664))
 new[key]=x
for key in ['tap','monk','wiz','canni','pal','sk','rng','brd','palshm']:
 x=copy.deepcopy(cases[key+'1'])
 for it in x['builds'][0]['equipment']:it['id']-=200000
 new[key+'0']=x
(o/'matched.json').write_text(json.dumps(new))
put(b,t+'/matched.json',json.dumps(new).encode())
s=go('cat','accessrun.py').decode().replace('accesscases.json','matched.json').replace('accessruns','matchedruns').replace('accessprobe','rolesprobe').replace("'access'+name","'matched'+name")
put(b,t+'/runmatch.py',s.encode())
print(go('sh','-c','python3 runmatch.py >match.log 2>&1;tail -2 match.log').decode())
