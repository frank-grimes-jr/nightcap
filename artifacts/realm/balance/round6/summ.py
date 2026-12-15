from setup import *
s="""import json,csv,collections as co
from pathlib import Path
out=[]
for f in Path('skills6').glob('*.json'):
 k,boss,seed=f.stem.split('-')
 x=json.load(open(f));e=x['encounter'];pl=e['player_entity_id']
 d=co.Counter();hits=co.Counter()
 for r in e['damage_ledger']:
  if r['depth'] or r['ms']<=0:continue
  t=r['skill'] if r['source']==pl else 'pet'
  if r['requested']>0:d[t]+=max(0,r['hp_before']-max(0,r['hp_after']));hits[t]+=1
 out.append(dict(plan=k,boss=boss,seed=seed,aa=x['builds'][0]['aa_spent'],result=e['result'],seconds=e['elapsed_ms']/1000,hp_left=e['trace'][-1]['npc_hp'],bow=d[7],backstab=d[8],frenzy=d[74],pet=d['pet'],song_pct=round(100*e['songs6']/max(1,e['samples6']),1),songs=sum(z['accepted'] and z['spell'] in [1759,714,1760] for z in e['attempts'])))
with open('skills6.csv','w',newline='') as f:
 w=csv.DictWriter(f,list(out[0]));w.writeheader();w.writerows(out)
for k in sorted({r['plan'] for r in out}):
 v=[r for r in out if r['plan']==k];print(k,len(v),sum(r['result']=='npc_death' for r in v if r['boss']=='108509'),*[round(sum(r[p] for r in v)) for p in ['bow','backstab','frenzy','pet','song_pct','songs']])
"""
put(b,t+'/summary6.py',s.encode());print(go('python3','summary6.py').decode());(a/'round6/skills6.csv').write_bytes(go('cat','skills6.csv'))
