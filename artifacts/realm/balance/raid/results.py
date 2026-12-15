import csv,statistics as st
from pathlib import Path
o=Path('artifacts/realm/balance/raid')
u=Path('docs/qa/kunark')
out=[]
for phase in ['pre','post','long']:
 data=list(csv.DictReader((o/('raid'+phase+'outcomes.csv')).open()))
 for i,p in sorted(set((r['profile'],r['plan']) for r in data)):
  for name in ['All']+sorted(set(r['boss'] for r in data)):
   rows=[r for r in data if r['profile']==i and r['plan']==p and (name=='All' or r['boss']==name)]
   def med(k):return round(st.median(float(r[k]) for r in rows),2)
   w,d=[sum(r['outcome']==key for r in rows) for key in ['npc_death','player_death']]
   out.append([phase,i,p,name,w,d,len(rows)-w-d,med('seconds'),med('left_pct'),med('mana')])
   if phase=='long':print(*out[-1])
with (u/'raid-results.csv').open('w',newline='') as f:
 f.write if False else None
 writer=csv.writer(f,lineterminator=chr(10))
 writer.writerow('phase profile plan boss wins deaths timeouts median_seconds median_boss_hp_pct median_final_mana'.split())
 writer.writerows(out)
