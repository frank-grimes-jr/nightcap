from pathlib import Path
exec((Path(__file__).parent/'summary.py').read_text().split("print('shared'")[0])
from statistics import median
for i in sorted(k):
 if i not in c and any(x[2] in (102112,89154,91093) for x in k[i]) and i+600000 in kt:
  x=kt[i];print(i,x['name'],x['slots'],x['classes'],x['focuseffect'],x['worneffect'],x['augslot3type'])
for slot in (131072,262144,4,1536,4096,128,524288,8192):
 for label,r,t,level in [('C',c,ct,50),('K',k,kt,60)]:
  pool=[t[i+600000] for i in r if i+600000 in t and t[i]['slots']==slot and t[i+600000]['reqlevel']<=level and min(r[i])[0]>=51 and not any(z=='veeshan' for _,z,*_ in r[i])]
  if pool: print(slot,label,len(pool),*[median(x[f] for x in pool) for f in ['hp','mana','healamt','spelldmg','ac']])
