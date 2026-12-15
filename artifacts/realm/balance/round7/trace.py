from setup import *
o=a/'round7'
s=go('cat','summary6.py').decode().replace("Path('skills6')","Path('round7')").replace('skills6.csv','round7.csv').replace("out.append(dict(plan","out.append(dict(pet_time=e['pet_alive7']/20,low_time=e['pet_low7']/20,pet_heals=e['pet_heals7'],pet_loss=e['pet_first7'],mana=e['trace'][-1]['player_mana'],plan")
s=s.split('for k in sorted')[0]
s=s.replace("d=co.Counter();","assert int(boss)==e['npc_id'] and e['initial_state']['npc_engaged'] and e['initial_state']['npc_ai'] and int(seed)==x['native_rng_seed'];d=co.Counter();")
put(b,t+'/trace7.py',s.encode());go('python3','trace7.py')
(o/'combat.csv').write_bytes(go('cat','round7.csv'))
import csv,statistics as st
r=list(csv.DictReader((o/'combat.csv').open()))
for k in sorted(set(v['plan'] for v in r)):
 v=[i for i in r if i['plan']==k]
 print(k,len(v),v[0]['aa'],[(id,sum(x['result']=='npc_death' for x in v if x['boss']==id)) for id in sorted({x['boss'] for x in v})],*[round(sum(float(x[n]) for x in v)) for n in ['bow','backstab','frenzy','pet','pet_heals','pet_time','low_time']])
