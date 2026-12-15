from setup import *
import copy
p=json.loads(go('cat','extend5.json'))
r=json.loads(go('cat','pal5/dungeon55-108509-1.json'))['builds'][0]['aa_purchases']
terms=['Combat Agility','Combat Stability','Stalwart Endurance','Physical Enhancement','Natural Durability','Sturdiness','Critical Mend','Healing Adept','Healing Gift','Fury of Magic','Rapid Strikes','Flurry','Kick Mastery','Stonewall','Delay Death','Planar Power','Natural Healing','Veteran','Innate Defense','Double Riposte','Combat Fury','Speed of the Knight','Hastened Mend','Improved Mend','Tactical Mastery']
ids=[x['rank_id'] for x in sorted(r,key=lambda x:next((j for j,t in enumerate(terms) if t in x['name']),999))]
new={}
for lv in [55,60]:
 for budget in [200,500,1000,2000]:
  x=copy.deepcopy(p['dungeon'+str(lv)])
  x['builds'][0].update(aa_budget=budget,aa_rank_ids=ids*2)
  new[f'priority{budget}lv{lv}']=x
put(b,t+'/priority5.json',json.dumps(new).encode())
s=go('cat','extend5.py').decode().replace('extend5.json','priority5.json')
s=s[:s.index("for k in ['worn55")]+"""for k in cases:
 for seed in range(1,11):
  if not call(k,108509,seed):quit()
"""
put(b,t+'/priority5.py',s.encode())
print(go('sh','-c','python3 priority5.py >priority5.log 2>&1;tail -3 priority5.log').decode())
