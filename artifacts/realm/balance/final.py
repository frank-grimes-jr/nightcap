from pathlib import Path
import json,csv,collections,statistics as st
pool=json.load(open('pool.json'))
R=[]
for f in sorted(Path('evidence').glob('*.json')):
 parts=list(map(int,f.stem.split('-')[-6:]))
 i,t,boss,seed,heal=parts[-5:]
 mode=parts[0] if len(parts)>5 else 0
 x=json.load(f.open());b=x['builds'][0]
 assert b['aa_spent']==200
 pet=i==13
 e=x['pet_probe']['combat'] if pet else x['encounter']
 end=e['trace'][-1];start=e['trace'][0]
 if not pet:
  assert e['initial_state']['npc_engaged'] and e['initial_state']['npc_ai'] and e['npc_id']==boss
  assert {1539,20,488}<={v['spell'] for v in e['preparation']['final_state']['buffs']}
  assert e['elapsed_ms']==end['ms']
  assert all(v['spell'] in (heal,mode or 1658) for v in e['attempts'])
 else:
  assert e['pet_ids'] and e['commands']
  assert x['pet_probe']['final']['pets'][0]['spell']==(mode or 633)
 ms=end['ms'];sec=ms/1000
 hp='boss_hp' if pet else 'npc_hp'
 hits=[r for r in e['damage_ledger'] if r['depth']==0 and r['source'] in (e['pet_ids'] if pet else [e['player_entity_id']])]
 def total(h):return sum(max(0,r['hp_before']-max(0,r['hp_after'])) for r in h)
 def rate(n):return round(n/sec,1)
 led=e.get('player_ledger',{})
 name=pool['raid'][str(boss)].strip('#').replace('_',' ')
 row=dict(series=f.stem.split('-')[0] if len(f.stem.split('-'))==7 else 'baseline',boss=name,profile={7:'Monk',12:'Wizard',13:'Pet'}[i],gear=b['tier'],seed=seed,heal=heal,mode=mode or {7:180,12:1658,13:633}[i],result=e['result'],seconds=sec,remaining_pct=round(100*max(0,end[hp])/start[hp],1),dps=rate(total(hits)),melee=rate(total(r for r in hits if r['spell']==65535)),spell=rate(total(r for r in hits if r['spell']!=65535)),net=rate(start[hp]-max(0,end[hp])),hp=start.get('player_hp',''),mana=start.get('player_mana',''),mana_end=end.get('player_mana',''),ac=b['ac_sum'],healing=b['heal_amount'],spell_damage=b['spell_damage'],aa=b['aa_spent'],pet_hp=start['pets'][0]['max_hp'] if pet else '',hps=rate(sum(r['healed'] for r in led.get('healing',[]) if 0<=r['ms']<=ms)) if not pet else '',incoming=rate(sum(r['lost_hp'] for r in led.get('incoming',[]) if 0<=r['ms']<=ms)) if not pet else '',heal_starts=sum(r['accepted'] and r['spell']==heal for r in e.get('attempts',[])))
 R.append(row)
with open('results.csv','w',newline='') as o:
 w=csv.DictWriter(o,fieldnames=list(R[0]));w.writeheader();w.writerows(R)
print(len(R))
for k in sorted(set((r["series"],r['profile'],r['mode'],r['heal'],r['gear']) for r in R)):
 rows=[r for r in R if (r["series"],r['profile'],r['mode'],r['heal'],r['gear'])==k and r['boss'] not in ('Venril Sathir','Trakanon')]
 print(*k,len(rows),sum(r['result'] in ['boss_death','npc_death'] for r in rows),sum(r['result']=='timeout' for r in rows),*(round(st.median([r[c] for r in rows if r[c]!=''] or [0])) for c in ['seconds','dps','spell','hps','incoming','remaining_pct']))
