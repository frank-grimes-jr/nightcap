from pathlib import Path
import json,csv,sys,collections as co,statistics as st
folder=sys.argv[1]
rows=[]
for f in sorted(Path(folder).glob('*.json')):
 plan,boss,seed=f.stem.split('-')
 x=json.loads(f.read_bytes())
 e=x['encounter'];tr=e['trace'];end=e['elapsed_ms'];sec=end/1000
 assert int(boss)==e['npc_id'] and e['initial_state']['npc_engaged'] and e['initial_state']['npc_ai']
 assert (e['result']=='timeout' and sec==900) or e['result'] in ('npc_death','player_death')
 pl=e['player_entity_id']
 d=co.Counter();tap={}
 for hit in e['damage_ledger']:
  if hit['depth'] or not 0<hit['ms']<=end:continue
  amt=max(0,hit['hp_before']-max(0,hit['hp_after']))
  d[hit['spell'] if hit['source']==pl else 'pet']+=amt
  if hit['spell']==1613 and hit['source']==pl and amt:tap[hit['ms']]=hit['requested']
 hl=[h for h in e['player_ledger']['healing'] if 0<h['ms']<=end]
 ht=[h for h in hl if h['ms'] in tap]
 casts=co.Counter(z['spell'] for z in e['attempts'] if z['accepted'])
 def active(k):return round(100*st.mean(bool(z.get(k)) for z in tr[:-1]),2)
 debits=co.Counter(v['player_mana']-n['player_mana'] for v,n in zip(tr,tr[1:]) if v['player_casting']==1613 and v['player_mana']-n['player_mana']>100)
 balance=[n['player_mana']-v['player_mana'] for v,n in zip(tr,tr[1:]) if v['player_casting']==754 and n['player_casting']==0]
 rows.append(dict(plan=plan,boss=boss,seed=seed,AA=x['builds'][0]['aa_spent'],result=e['result'],sec=sec,left=0 if e['result']=='npc_death' else round(100*tr[-1]['npc_hp']/tr[0]['npc_hp'],1),mana=tr[-1]['player_mana'],initial=tr[0]['player_mana'],hp=tr[0]['player_hp'],dealt=sum(d.values()),pet=d['pet'],bane=d[1590],splurt=d[1620],slow=active('slow'),malo=active('malo'),dot=active('bane'),canni=casts[754],can_delta=sum(balance),slowcasts=casts[1588],malocasts=casts[1578],tapdmg=d[1613],taps=len(tap),tapevents=len(ht),tapraw=sum(v['requested'] for v in ht),tapheal=sum(v['healed'] for v in ht),totalheal=sum(v['healed'] for v in hl),cost=debits.most_common(1)[0][0] if debits else 0))
assert len({(r['plan'],r['boss'],r['seed']) for r in rows})==len(rows)
with open(folder+'.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print(len(rows))
for p in sorted(set(x['plan'] for x in rows)):
 v=[x for x in rows if x['plan']==p]
 def s(k):return sum(r[k] for r in v)
 print(p,v[0]['AA'],''.join(str(sum(r['result']=='npc_death' and int(r['boss'])==b for r in v)) for b in [108509,108512,108517,108511,108513,108510]),sum(r['result']=='timeout' for r in v),round(s('tapheal')/max(1,s('totalheal'))*100),round(s('tapraw')/max(1,s('tapdmg')),2),int(st.median(r['cost'] for r in v)),*[round(s(k)/len(v),1) for k in ('slow','malo','dot','canni')],*[round(s(k)/s('sec'),1) for k in ('pet','bane')])
