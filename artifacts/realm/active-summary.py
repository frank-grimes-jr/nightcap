from pathlib import Path
import csv,statistics
from collections import defaultdict,Counter
q=Path(__file__).resolve().parent
def read(e):
 r=defaultdict(set)
 for z,n,name,l,i in csv.reader((q/f'active-routes{e}.tsv').open(encoding='utf8'),delimiter='\t'):
  r[int(i)].add((int(l),z,int(n),name))
 t={int(x['id']):{k:(v if k=='name' else int(v)) for k,v in x.items()} for x in csv.DictReader((q/f'active-items{e}.tsv').open(encoding='utf8'),delimiter='\t')}
 return r,t
c,ct=read(0);k,kt=read(1)
print('shared',len(set(k)&set(c)),len(set(k)-set(c)))
def summary(source,ids,t,offset=600000):
 rows=[t[i+offset] for i in ids if i+offset in t]
 if not rows:return
 print(source,len(rows),'positive hp,mana,heal,dmg,atk,focus,worn,haste,proc,click',*[sum(x[f]>0 for x in rows) for f in ['hp','mana','healamt','spelldmg','attack','focuseffect','worneffect','haste','proceffect','clickeffect']],'medians/positive',*[statistics.median([x[f] for x in rows if x[f]>0] or [0]) for f in ['hp','mana','healamt','spelldmg','attack','ac']])
 weapons=[x for x in rows if x['damage'] and x['delay'] and x['itemtype'] in (0,1,2,3,4,5,35,45)]
 if weapons:print('weapons',len(weapons),round(statistics.median(x['damage']/x['delay'] for x in weapons),3))
for era,r,t in [('Classic',c,ct),('Kunark',k,kt)]:
 for off in [0,600000]:summary(era+'56+', [i for i in r if min(r[i])[0]>=56],t,off)
for key,ids in [('unique',set(k)-set(c)),('shared',set(k)&set(c)),('unique >=56',[i for i in k if i not in c and min(k[i])[0]>=56]),('VP',[i for i in k if any(z=='veeshan' for l,z,n,p in k[i])]),('3 bosses',[i for i in k if any(n in (102112,89154,91093) for l,z,n,p in k[i])])]:summary(key,ids,kt)
for i in k:
 if i+600000 not in kt:
  x=kt[i]
  if any(x[f]>0 for f in ['damage','ac','hp','mana','bardvalue','clickeffect','worneffect','focuseffect','proceffect','astr','aagi','aint','awis','asta','adex','acha']):print('check',i,x['name'],x['bardvalue'],x['clickeffect'])
print('missing',len([i for i in k if i+600000 not in kt]),'full',len([i for i in k if i+600000 in kt]))

