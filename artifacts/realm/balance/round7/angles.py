from setup import *
import csv
s=go('cat','trace7.py').decode().replace('round7','practice7')
put(b,t+'/angles.py',s.encode());go('python3','angles.py')
data=go('cat','practice7.csv');v=list(csv.DictReader(data.decode().splitlines()))
print(len(v))
for k in sorted({x['plan'] for x in v}):
 r=[i for i in v if i['plan']==k]
 print(k,len(r),set(i['seconds'] for i in r),[sum(int(i[t]) for i in r) for t in ['bow','backstab','frenzy']])
if len(v)==35:
 with open('docs/qa/kunark/continuity-practice.csv','w',newline='') as f:
  wr=csv.DictWriter(f,list(v[0]),lineterminator='\n');wr.writeheader();wr.writerows(sorted(v,key=lambda i:(i['plan'],i['seed'])))
