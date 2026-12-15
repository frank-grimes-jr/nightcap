from setup import *
import copy
o=a/'round7'
assert d('network','inspect',h,'--format','{{.Internal}}').strip()==b'true' and query('select count(*) from character_data')=='0'
p=json.loads((a/'round6/skills6.json').read_text())
cases={}
for label in ['rogue','rng','zerk','mage','bst']:
 x=p[label+'1']
 for k in [0,1,2]:
  v=copy.deepcopy(x);u=v['builds'][0];e=v['encounter']
  if label in ['mage','bst']:
   if k==0:v=copy.deepcopy(p[label+'0'])
   if k==2:e['care7']=True
  else:
   if k==0:e['special6']=0
   if k==2:
    if label=='rng':e['pull6']=False
    else:
     for it in u['equipment']:
      if it['slot']==13:it['id']=605606 if label=='zerk' else 605754
  cases[label+str(k)]=v
p=json.loads((a/'round5/vp5.json').read_text())
for k,v in p.items():
 u=v['builds'][0];u.update(aa_rank_ids=[i['rank_id'] for i in json.loads((a/'round6/accepted6.json').read_text())],aa_budget=3402)
 cases[k]=v
for name,item,slot in [('crown',610913,2),('boots',624616,19)]:
 v=copy.deepcopy(p['avenger'])
 for it in v['builds'][0]['equipment']:
  if it['slot']==slot:it.update(id=item,augments=[])
 cases[name]=v
put(b,t+'/round7.json',json.dumps(cases).encode());(o/'cases.json').write_text(json.dumps(cases))
s=(a/'round6/run.py').read_text().split('def batch')[0].replace('skills6probe','review7probe').replace('skills6','round7')
s+="""
def batch(group):
 for k in group:
  for boss in ([108509,108517] if k[-1].isdigit() else [108513,108511,108510]):
   for seed in [1,2,3,4,5]:
    if not call(k,boss,seed):break
groups={}
for k,v in cases.items():groups.setdefault(v['builds'][0]['test_character_id'],[]).append(k)
with cf.ThreadPoolExecutor(5) as ex:list(ex.map(batch,groups.values()))
"""
put(b,t+'/round7.py',s.encode());(o/'run.py').write_text(s)
print(go('sh','-c','test -x review7probe && python3 round7.py >round7.log 2>&1;tail -4 round7.log').decode())
