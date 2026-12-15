from setup import *
import csv,statistics as st
o=a/'round7'
s=go('cat','trace7.py').decode()
for tag in ['stack7','caster7']:
 put(b,t+'/convert7.py',s.replace('round7',tag).encode())
 go('python3','convert7.py')
 (o/(tag+'.csv')).write_bytes(go('cat',tag+'.csv'))
 r=list(csv.DictReader((o/(tag+'.csv')).open()))
 for k in sorted({x['plan'] for x in r}):
  v=[x for x in r if x['plan']==k]
  print(k,len(v),[sum(x['result']=='npc_death' for x in v if x['boss']==z) for z in sorted({y['boss'] for y in v})],st.median(float(x['seconds']) for x in v))
