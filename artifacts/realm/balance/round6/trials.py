from setup import *
import copy
o=a/'round6'
assert query('select count(*) from character_data')=='0' and d('network','inspect',h,'--format','{{.Internal}}').strip()==b'true'
p={}
for name in ['inputs','extra5']:p.update(json.loads((a/'round5'/(name+'.json')).read_text()))
cases={}
for key,feat,wep,spell in [('rng1',7,605758,0),('rogue1',8,607222,0),('zerk1',74,0,0),('brd1',-1,0,0),('mage1',0,0,1678),('bst1',0,0,2631)]:
 for on in [0,1]:
  x=copy.deepcopy(p[key]);u=x['builds'][0];en=x['encounter']
  if wep:
   for it in u['equipment']:
    if it['slot']==(11 if feat==7 else 13):it.update(id=wep,augments=[])
  if feat==7:en.update(pull6=True,return_to_melee=False)
  if on:
   en['special6']=feat
   if spell:
    en.update(water=True,pet6=u['classes'][2]);en['preparation']['spell_ids'].append(spell)
  cases[key[:-1]+str(on)]=x
(o/'skills6.json').write_text(json.dumps(cases))
put(b,t+'/skills6.json',json.dumps(cases).encode())
s=(a/'round5/round5.py').read_text().split('def batch')[0].replace("round5","skills6").replace('roundprobe','skills6probe').replace('.exists():return','.exists():return True')
s+="""
def batch(base):
 for on in ['1','0']:
  for boss in [108509,89154]:
   for seed in [1,2,3,4,5]:
    if not call(base+on,boss,seed):break
with cf.ThreadPoolExecutor(5) as ex:list(ex.map(batch,sorted(set(k[:-1] for k in cases))))
"""
put(b,t+'/skills6.py',s.encode());(o/'run.py').write_text(s)
print(go('sh','-c','python3 skills6.py >skills6.log 2>&1;tail -4 skills6.log').decode())
