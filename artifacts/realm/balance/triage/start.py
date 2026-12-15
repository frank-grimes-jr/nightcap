from setup import *
o=a/'triage'
s=go('cat','newdisc.py').decode().replace("out=root/'next_disc'","out=root/'triage_runs'").replace("'./tuned'","'./triage'").replace('936800+i','base+i').replace('def call(policy,','def call(base,policy,')
s=s.replace(" enc=data['encounter']", """ if policy in ('resist','combo','stack'):
  costs=json.load(open(f'next_int/none-{mode}-{i}-2-108517-1-9.json'))['builds'][0]['aa_purchases']
  drop=[v['rank_id'] for v in costs if v['cost']==1][-12:]
  assert len(drop)==12
  b['aa_rank_ids']=[r for r in b['aa_rank_ids'] if r not in drop]+[652,653,654]
  if policy=='stack':
   b['aa_rank_ids']+=[1284,1285,1286];b['aa_budget']=218
 enc=data['encounter']""").replace("enc.update(active_aa_policy='rounding_tenacity')","enc.update(active_aa_policy='rounding_tenacity',emergency=1518 if policy in ('urgent','combo') else 0)")
s=s[:s.index('rules={')]+"""
rules={p:dict(QA_HEAL='55',QA_DISC='0') for p in ['resist','combo','urgent','remedy','light','stack','base']}
def batch(job):
 base,i,plans=job
 for policy in plans:
  for seed in range(1,4):
   for boss in bosses[2:]:
    if policy=='stack' and boss not in (108510,108511,108513):continue
    if policy=='base' and (seed>1 or boss!=108510):continue
    call(base,policy,600 if i==7 else 1640,i,2,boss,seed,{'remedy':1518,'light':1519}.get(policy,9))
jobs=[(base,i,plans) for i in (7,12) for base,plans in [(936500,['resist','combo']),(936700,['remedy','urgent']),(936800,['light','stack','base'])]]
with cf.ThreadPoolExecutor(6) as ex:list(ex.map(batch,jobs))
"""
(o/'matrix.py').write_text(s)
put(b,t+'/matrix_triage.py',s.encode())
print(go('sh','-c','mkdir -p triage_runs; test -x triage && python3 matrix_triage.py >triage.log 2>&1;tail -3 triage.log'))
