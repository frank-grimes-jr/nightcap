import csv,json,statistics as st,collections as co
from pathlib import Path
bosses=json.load(open('pool.json'))['raid']
R=[];L={}
def read(p):return json.load(open(p))
def save(file,rows):
 with open(file,'w',newline='') as out:
  w=csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for folder,pattern in [('next_int','none-*'),('next_int','save70-*'),('next_disc','def-*'),('next_disc','evade-*'),('triage_runs','*')]:
 for f in sorted(Path(folder).glob(pattern+'.json')):
  policy,mode,i,t,k,seed,heal=f.stem.split('-')
  x=read(f);b=x['builds'][0];e=x['encounter'];end=e['elapsed_ms'];tr=e['trace'];a=tr[-1];sec=end/1000
  assert e['initial_state']['npc_ai'] and e['initial_state']['npc_engaged'] and e['npc_id']==int(k)
  assert b['aa_spent']==(218 if policy=='stack' else 200)
  if policy=='base':
   prior=read(Path('next_int')/f.name.replace('base-','none-'))['encounter']
   for field in ['trace','result','attempts','elapsed_ms','player_ledger']:assert e[field]==prior[field],field
   continue
  exp={'stack':125,'cap':105,'capfast':105,'optimized':105,'guarded':75,'combo':75,'resist':75}.get(policy,0)
  assert e.get('stunAA',0)==exp and e.get('stunItem',0)==0
  if i=='7' and policy in ('none','def','evade'):L[k,seed,policy]=e
  starts=co.Counter(v['spell'] for v in e['attempts'] if v['accepted'])
  intr=co.Counter();last=None;resists=0
  for v in e['events']:
   if v['ms']>end:continue
   if v.get('string_id')==9077:resists+=1
   if v.get('source')!=e['player_entity_id']:continue
   if v['type']=='begin_cast':last=v
   if v['type']=='interruption' and v['id']==439 and last and 0<=v['ms']-last['ms']<=last['raw_cast_ms']:
    intr[last['spell']]+=1;last=None
  hl=[v for v in e['player_ledger']['healing'] if 0<v['ms']<=end]
  def total(field):return sum(z[field] for z in hl)
  stun=sum(z['stunned'] for z in tr[:-1])
  R.append(dict(plan=policy,profile='Monk' if i=='7' else 'Wizard',boss=bosses[k].replace('_',' '),seed=seed,aa=b['aa_spent'],stun_AA=exp,stunned_samples=stun,samples=len(tr)-1,resist_messages=resists,outcome=e['result'],seconds=sec,left_pct=round(100*max(0,a['npc_hp'])/tr[0]['npc_hp'],2),mana=a['player_mana'],died_low=int(e['result']=='player_death' and a['player_mana']<min([int(heal)==1518 and 167 or int(heal)==1519 and 355 or 185,167 if policy in ('urgent','combo','rescue','guarded') else 999])),superior=starts[9],remedy=starts[1518],divine=starts[1519],interrupts=sum(intr[j] for j in [9,1518,1519]),healed=total('healed'),requested=total('requested'),hps=round(total('healed')/sec,1)))
assert len(R)==450 and len({(x['profile'],x['plan'],x['seed'],x['boss']) for x in R})==450
save('outcomes.csv',R)
M=[]
for k,seed in sorted({(k,n) for k,n,_ in L}):
 runs=[L[k,seed,p] for p in ('none','def','evade')]
 end=min([150000]+[e['elapsed_ms'] for e in runs])
 for p,e in zip(['none','def','evade'],runs):
  if p!='none':
   assert e['discs'][0]['started']
   assert all(any(v['spell']==e['discs'][0]['id'] for v in z['aa_state']['buffs']) for z in e['trace'] if 500<=z['ms']<end)
  hits=[v for v in e['damage_ledger'] if v['depth']==0 and v['source']==e['player_entity_id'] and v['spell']==65535 and 500<=v['ms']<end]
  dmg=sum(max(0,v['hp_before']-max(0,v['hp_after'])) for v in hits)
  inc=sum(max(0,v['lost_hp']) for v in e['player_ledger']['incoming'] if 500<=v['ms']<end)
  M.append(dict(plan=p,boss=bosses[k].replace('_',' '),seed=seed,seconds=(end-500)/1000,attempts=len(hits),hits=sum(v['hp_after']<v['hp_before'] for v in hits),damage=dmg,incoming=inc))
save('melee.csv',M)
for p in ['none','def','evade']:
 v=[r for r in M if r['plan']==p];s=lambda c:sum(x[c] for x in v)
 print(p,*[round(n,2) for n in [s('seconds'),s('damage')/s('seconds'),s('incoming')/s('seconds'),s('hits')/s('attempts'),s('damage')/s('hits')]])
for i in ['Monk','Wizard']:
 for p in ['none','resist','cap','remedy','urgent','combo','rescue','guarded','light','capfast','optimized','save70','rescue','guarded','stack','def','evade']:
  v=[r for r in R if r['profile']==i and r['plan']==p]
  if not v:continue
  print(i,p,len(v),sum(x['outcome']=='npc_death' for x in v),sum(x['outcome']=='player_death' for x in v),*[round(st.median(x[c] for x in v),1) for c in ('seconds','left_pct')],*[sum(x[c] for x in v) for c in ('stunned_samples','resist_messages','died_low','remedy')])
