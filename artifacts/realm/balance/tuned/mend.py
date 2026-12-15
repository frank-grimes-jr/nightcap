from setup import *
s=go('cat','guards.py').decode()
s=s[:s.index('for k in [')].replace("def case(kind,exe):","def case(kind,exe,boss,seed):").replace("e['duration_ms']=75000","e.update(duration_ms=600000,npc_id=boss,npc_position=pool['pos'][str(boss)])").replace('name=kind+exe',"name=f'mend-{boss}-{seed}'").replace("NIGHTCAP_BALANCE_RNG_SEED='1'","NIGHTCAP_BALANCE_RNG_SEED=str(seed)").replace("root/'guardtests'","root/'mend_qa'")
s+="""
for boss in bosses[2:]:
 for seed in [1,2,3]:
  v=case('mend','tuned',boss,seed)
  e=v['encounter']
  assert v['builds'][0]['aa_spent']==200 and all(r['timer_after']==270 for r in e['mend_requests'])
  print(boss,seed,e['result'],len(e['mend_requests']),flush=True)
"""
put(b,t+'/mendqa.py',s.encode())
print(go('sh','-ec','python3 mendqa.py >mendqa.log 2>&1;tail -2 mendqa.log'))
