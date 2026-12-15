import csv
from pathlib import Path
out=Path('docs/qa/kunark')
rows=list(csv.DictReader(open('artifacts/realm/encounters/Spawns.csv',encoding='utf-8-sig')))
hours={86014:6,89154:6,91093:6,94009:6,96089:6,102112:6,105153:3,81205:1,**dict.fromkeys(range(108500,108509),2),**dict.fromkeys([108509,108510,108511,108512,108513,108517],12)}
times=[];echoes=set()
for r in rows:
 n=int(r['ID'])
 if n in hours:
  assert r['Share_pct']=='100.0'
  sec=hours[n]*3600
  times.append([int(r['Spawn']),r['Zone'],int(r['Group']),n,int(r['Timer_s']),int(r['Variance_s']),sec,round(int(r['Variance_s'])*sec/int(r['Timer_s']))])
 if n in (89139,103161):echoes.add((int(r['Group']),n,int(r['Weight'])))
print(len(times),len(echoes))
for title,head,data in [('timers','spawn zone group_id npc old_time old_var new_time new_var',times),('echoes','group_id npc weight',echoes)]:
 with (out/(title+'.csv')).open('w',newline='') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(head.split());w.writerows(sorted(data))
