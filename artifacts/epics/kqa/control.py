from matrix import *
for p in [2,6,7,10,11,12,13,14]:
 for a in [0,1]:
  i=item(p);i['id']-=800000*(1-a);i['control']=True
  call(f'primaryControl-{p}-{a}',p,a,1,102112,[i])
