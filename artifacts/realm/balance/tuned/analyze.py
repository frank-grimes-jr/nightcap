from pathlib import Path
import json,csv,collections,statistics as st
raids=json.load(open('pool.json'))['raid']
rows=[]
for folder in ['next_sustain','next_disc','next_int']:
 for f in sorted(Path(folder).glob('*.json')):
  policy,mode,i,t,k,seed,heal=f.stem.split('-')
  data=json.load(f.open());e=data['encounter'];b=data['builds'][0]
  assert b['aa_spent']==200 and int(k)==e['npc_id'] and e['initial_state']['npc_ai'] and e['initial_state']['npc_engaged']
  ms=e['elapsed_ms'];tr=e['trace'];end=tr[-1];last=[r for r in tr if r['ms']>=ms-5000]
  assert ms==end['ms'] and 0<ms<=600000 and heal=='9'
  params=json.load(f.with_suffix('.in').open())
  assert params['builds'][0]['test_character_id']=={'next_disc':936800,'next_int':936500,'next_sustain':936700}[folder]+int(i)
  assert params['encounter']['npc_id']==int(k)
  died=e['result']=='player_death'
  def dmg(w):return sum(max(0,r['lost_hp']) for r in e['player_ledger']['incoming'] if ms-w<r['ms']<=ms)
  m=collections.Counter(r['string_id'] for r in e['events'] if r['type']=='message' and r['ms']<=ms)
  discs=e.get('discs',[])
  def count(id):return sum(r['id']==id and r['started'] for r in discs)
  aa=e['activated_aa']['actions']
  assert all(r['timer_after']==3600 for r in aa if r['started'])
  assert all(r['timer']=={4499:580,4503:418,4670:2400}[r['id']] for r in discs if r['started'])
  mend=e['mend_requests']
  assert all(r['timer_after']==360 for r in mend)
  on=[r for r in tr if any(v['spell']==5938 for v in r['aa_state']['buffs'])]
  row=dict(policy=policy,profile='Monk' if i=='7' else 'Wizard',boss=raids[k].replace('_',' '),seed=seed,outcome=e['result'],seconds=ms/1000,boss_left=round(100*max(0,end['npc_hp'])/tr[0]['npc_hp'],1),start_mana=tr[0]['player_mana'],end_mana=end['player_mana'],min_mana=min(v['player_mana'] for v in tr),low_death=int(died and end['player_mana']<185),stun_death=int(died and any(v['stunned'] for v in last)),fear_death=int(died and any(v['feared'] for v in last)),heal_at_death=int(died and end['player_casting']==9),nuke_at_death=int(died and end['player_casting'] in (1640,1641)),recent_flurry=int(died and any(v.get('string_id')==1045 and ms-5000<=v['ms']<=ms for v in e['events'])),damage_last5=dmg(5000),damage_last3=dmg(3000),heal_starts=sum(v['accepted'] and v['spell']==9 for v in e['attempts']),heal_messages=m[9068],interrupt_messages=m[439],regained_concentration=m[270],fizzles=m[173],tenacity_starts=sum(v['started'] for v in aa),tenacity_seconds=round((on[-1]['ms']-on[0]['ms'])/1000,1) if on else 0,mends=len(mend),defensive=count(4499),evasive=count(4503),fortitude=count(4670),endurance=end.get('endurance',e.get('final_end','')),heals_last5=sum(r['healed'] for r in e['player_ledger']['healing'] if ms-5000<=r['ms']<=ms))
  row.update(heal_interrupts='',nuke_interrupts='',heal_interrupted_last5='',nuke_starts=sum(v['accepted'] and v['spell']==1640 for v in e['attempts']))
  if folder=='next_int':
   if policy=='none':row['policy']='packet'
   recent=None; hi=[]; ni=[]
   for event in e['events']:
    if event.get('source')!=e['player_entity_id'] or event['ms']>ms:continue
    if event['type']=='begin_cast':recent=event
    elif event['type']=='interruption' and event['id']==439:
     if recent and 0<=event['ms']-recent['ms']<=recent['raw_cast_ms']:
      if recent['spell']==9:hi.append(event['ms'])
      if recent['spell']==1640:ni.append(event['ms'])
     recent=None
   row.update(heal_interrupts=len(hi),nuke_interrupts=len(ni),heal_interrupted_last5=int(died and any(i>=ms-5000 for i in hi)))
  rows.append(row)
assert len(rows)==414
with open('tuned.csv','w',newline='') as out:
 w=csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(len(rows))
for i in ['Monk','Wizard']:
 for pol in ['control','early','resource','both','later','none','def','evade','def70','packet','evade70','save70']:
  v=[x for x in rows if x['profile']==i and x['policy']==pol]
  if not v:continue
  print(i,pol,len(v),sum(x['outcome']=='npc_death' for x in v),sum(x['outcome']=='player_death' for x in v),*[round(st.median(x[k] for x in v)) for k in ['seconds','boss_left']],*[sum(x[k] for x in v) for k in ['low_death','stun_death','heal_at_death','interrupt_messages','mends','defensive','evasive','fortitude']])
