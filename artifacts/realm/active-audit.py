from pathlib import Path
from collections import Counter,defaultdict
from statistics import median
import csv,json
q=Path(__file__).resolve().parent
items={int(row['id']):{k:(v if k=='name' else int(v)) for k,v in row.items()} for row in csv.DictReader((q/'items1.tsv').open(encoding='utf8'),delimiter='\t')}
routes=defaultdict(set)
for z,n,name,l,i in csv.reader((q/'routes1.tsv').open(encoding='utf8'),delimiter='\t'):
 routes[int(i)].add((int(l),z,int(n),name))
tiers=['Normal','Polished','Exalted','Ascended']
stats='hp mana healamt spelldmg ac attack damage delay haste heroic_str heroic_dex heroic_int heroic_wis'.split()
ids=sorted(routes)
print('routes',sum(map(len,routes.values())),len(ids),len(set(z for r in routes.values() for _,z,*_ in r)),len(items))
results=[]
def issues(i):
 row=[items.get(i+200000*n) for n in range(4)]
 if not all(row):return ['missing tier']
 out=[]
 for key in stats:
  vals=[v[key] for v in row]
  if any(b<a for a,b in zip(vals,vals[1:])) and key!='delay':out.append('decrease '+key)
 for key in ('slots','classes','itemtype'):
  if len({v[key] for v in row})>1:out.append('changed '+key)
 for key in ('focuseffect','worneffect','clickeffect','proceffect'):
  if row[0][key]>0 and row[-1][key]!=row[0][key]:out.append('changed '+key)
 for key in stats[:4]:
  if any(v[key]>0 and v[key]%5 and v[key]!=row[0][key] for v in row[1:]):out.append('round '+key)
 if any(v['reqlevel']>60 for v in row):out.append('level')
 return out
print(Counter(x for i in ids for x in issues(i)))
for i in ids:
 for n,t in enumerate(tiers):
  row=items.get(i+n*200000)
  if row:results.append(dict(base=i,tier=t,lowest_npc=min(routes[i])[0],zones=' '.join(sorted(set(z for _,z,*_ in routes[i]))),**row,review=' | '.join(issues(i))))
with open(q/'active-gear.csv','w',encoding='utf8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=results[0]);w.writeheader();w.writerows(results)
for lo,hi in ((0,255),(0,39),(40,50),(51,55),(56,255)):
 pool=[i for i in ids if lo<=min(routes[i])[0]<=hi]
 for n in ([0,1,2,3] if hi==255 and lo==0 else [3]):
  rows=[items[i+200000*n] for i in pool if i+200000*n in items]
  if not rows:continue
  print(lo,hi,tiers[n],len(rows),{k:median(x[k] for x in rows) for k in stats[:6]},[sum(x[k]>0 for x in rows) for k in ['focuseffect','worneffect','healamt','spelldmg','attack']],sum(any(x['augslot'+str(j)+'type']>0 for j in range(1,7)) for x in rows))
for i in ids:
 if any(n in (102112,89154,91093) for _,_,n,_ in routes[i]) and i+600000 in items:
  print(i,items[i]['name'],*[items[i+600000][k] for k in stats[:7]])


