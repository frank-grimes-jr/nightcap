from setup import *
o=a/'round6'
x=json.loads((o/'skills6.json').read_text())
k=json.loads((a/'round5/pal5.json').read_text())['worn51']
x['aaold']=k
x['aaretry']=json.loads(json.dumps(k))
x['aaretry']['builds'][0]['aa_rank_ids']*=4
put(b,t+'/pets6.json',json.dumps(x).encode())
s=(o/'run.py').read_text().split('def batch')[0].replace('skills6probe','pets6probe').replace('skills6.json','pets6.json')
s+="""
for k in ['aaold','aaretry']:call(k,89173,1)
for k in ['bst1','mage1']:
 for boss in [108509,89154]:
  for seed in [1,2,3,4,5]:
   if not call(k,boss,seed):break
"""
put(b,t+'/pets6.py',s.encode())
print(go('sh','-c','python3 pets6.py >pets6.log 2>&1;tail -5 pets6.log').decode())
