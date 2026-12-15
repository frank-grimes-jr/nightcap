from setup import *
import csv,collections as co,statistics as st
o=a/'round5'
s=(a/'access/metrics.py').read_text().split('print(len(rows))')[0]
s=s.replace(" rows.append(dict(plan", " rows.append(dict(plan")
put(b,t+'/measure5.py',s.encode())
rows=[]
for group in ['round5','pal5','extra5']:
 print(go('sh','-c',f'python3 measure5.py {group} 2>&1|tail -3').decode())
 data=go('cat',group+'.csv')
 (o/(group+'.csv')).write_bytes(data)
 rows.extend(csv.DictReader(data.decode().splitlines()))
for k in sorted(set(r['plan'] for r in rows)):
 v=[r for r in rows if r['plan']==k]
 print(k,len(v),v[0]['AA'],v[0]['hp'],v[0]['initial'],sum(r['result']=='npc_death' for r in v),''.join(str(sum(r['result']=='npc_death' and int(r['boss'])==n for r in v)) for n in [89173,89177,89144,89154,108509,108513,108511,108517,108512,108510]),int(st.median(float(r['cost']) for r in v)))
