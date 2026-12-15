from setup import *
import csv,collections as co
o=a/'round6'
put(b,t+'/verify6.py',b"""from pathlib import Path
import json,csv
for f in [Path('skills6'),Path('gear6')]:
 for j in f.glob('*.json'):
  k,n,seed=j.stem.split('-')
  x=json.load(open(j));e=x['encounter'];u=x['builds'][0];src=json.load(open(j.with_suffix('.in')))['builds'][0]
  assert int(n)==e['npc_id'] and e['initial_state']['npc_engaged'] and e['initial_state']['npc_ai']
  assert int(seed)==x['native_rng_seed'] and u['aa_spent']<=src['aa_budget']
  assert sorted((i['slot'],i['id'],str(i['augments'])) for i in u['equipped_items'])==sorted((i['slot'],i['id'],str(i['augments'])) for i in src['equipment'])
  if k in ['aaold','aaretry']:
   print(k,u['aa_spent'])
   if k=='aaretry':json.dump(u['aa_purchases'],open('replayed6.json','w'))
""".replace(b"str(i['augments'])",b"json.dumps(i['augments'],sort_keys=True)"))
print(go('python3','verify6.py').decode())
print(go('python3','summary6.py').decode())
(o/'skills6.csv').write_bytes(go('cat','skills6.csv'))
(o/'accepted6.json').write_bytes(go('cat','replayed6.json'))
assert len(go('sh','-c','ls gear6/*.json').splitlines())==80
go('python3','capture5.py','gear6')
(o/'gear6.csv').write_bytes(go('cat','gear6.csv'))
r=list(csv.DictReader((o/'gear6.csv').open()))
for k in sorted({x['plan'] for x in r}):
 v=[x for x in r if x['plan']==k]
 print(k,len(v),v[0]['AA'],v[0]['hp'],v[0]['initial'],v[0]['heal_amount'],sum(x['result']=='npc_death' for x in v))
