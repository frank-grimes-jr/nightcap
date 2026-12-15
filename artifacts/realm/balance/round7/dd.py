from setup import *
import copy
o=a/'round7'
p=json.loads((a/'round5/inputs.json').read_text())['wiz1']
cases={}
for name,item,main in [('plain',601608,662035),('robe',601629,662035),('staff',601608,606674),('both',601629,606674)]:
 x=copy.deepcopy(p)
 for it in x['builds'][0]['equipment']:
  if it['slot']==17:it['id']=item
  if it['slot']==13:it['id']=main
 cases[name]=x
put(b,t+'/caster7.json',json.dumps(cases).encode())
s=(o/'run.py').read_text().split('def batch')[0].replace('round7','caster7')+"""
for k in cases:
 for boss in [108509,108517]:
  for seed in range(1,6):
   if not call(k,boss,seed):break
"""
put(b,t+'/caster7.py',s.encode())
print(go('sh','-c','python3 caster7.py >caster7.log 2>&1;tail -3 caster7.log').decode())
