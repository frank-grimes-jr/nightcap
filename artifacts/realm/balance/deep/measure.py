from pathlib import Path
import csv,json,statistics as st,collections as co
read=lambda f:json.loads(f.read_bytes())
R=[]
for folder,count in [('fresh',80),('cast2',84),('healruns',36)]:
 files=sorted(Path(folder).glob('*.json'))
 print(folder,len(files),flush=True)
 for f in files:
  plan,mode,i,t,boss,seed,heal=map(str,f.stem.split('-'))
  mode=int(mode) if plan=='cast' else 0
  x=read(f);e=x['encounter'];tr=e['trace'];sec=e['elapsed_ms']/1000
  assert e['npc_id']==int(boss) and x['builds'][0]['aa_spent']==200 and e['stunAA']==75 and e['initial_state']['npc_engaged']
  if plan=='normal' and int(seed)<=3:
   base=read(Path('raidlong')/f.name.replace('normal','fast'))['encounter']
   assert base['trace']==tr
  if plan=='cast':
   a=read(f.with_suffix('.in'))['builds'][0]
   assert a['classes']==[1,2,int(i)]
   key=a['equipment'],a['aa_rank_ids']
   if 'prior' in globals():assert key==prior
   prior=key
  ledger=[v for v in e['damage_ledger'] if v['depth']==0 and 0<v['ms']<=sec*1000]
  def dmg(v):return max(0,v['hp_before']-max(0,v['hp_after']))
  dd=[v for v in ledger if v['spell']==mode and mode]
  dealt=sum(map(dmg,ledger))
  net=tr[0]['npc_hp']-max(0,tr[-1]['npc_hp'])
  incoming=[v for v in e['player_ledger']['incoming'] if 0<v['ms']<=sec*1000]
  healing=[v for v in e['player_ledger']['healing'] if 0<v['ms']<=sec*1000]
  def active(z):return any(v['spell'] in [836,838] for v in z['aa_state']['buffs'])
  debit=[v['player_mana']-n['player_mana'] for v,n in zip(tr,tr[1:]) if mode and v['player_casting']==mode and v['player_mana']-n['player_mana']>50]
  starts=co.Counter(v['spell'] for v in e['attempts'] if v['accepted'])
  R.append(dict(plan=plan,mode=mode,cls=i,boss=boss,seed=seed,result=e['result'],s=sec,left=round(100*(1-net/tr[0]['npc_hp']),2),mana=tr[-1]['player_mana'],initial=tr[0]['player_mana'],net=net,gross=dealt,recovered=dealt-net,auto=sum(v['spell']==65535 for v in ledger),debuff=round(100*st.mean(map(active,tr[:-1])),1),dot=sum(v['lost_hp'] for v in incoming if v['spell']==838),inc=sum(v['lost_hp'] for v in incoming),healed=sum(v['healed'] for v in healing),over=sum(v['requested']-v['healed'] for v in healing),heal=starts[int(heal)],cures=starts[96],dd=sum(map(dmg,dd)),paid=len(debit),mana_dd=sum(debit),hits=sum(dmg(v)>0 for v in dd),casts=starts[mode]))
 assert len(files)==count
with open('deep.csv','w',newline='') as out:
 w=csv.DictWriter(out,fieldnames=R[0]);w.writeheader();w.writerows(R)
