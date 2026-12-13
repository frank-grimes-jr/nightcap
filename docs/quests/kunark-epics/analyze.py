from pathlib import Path
import json,sys,csv,statistics

# Read retained diagnostic JSON. No database access or runtime changes.
root=Path(sys.argv[1])
names='Warrior Cleric Paladin Ranger Shadow_Knight Druid Monk Bard Rogue Shaman Necromancer Wizard Magician Enchanter Beastlord Berserker Warrior_split'.split()
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('class budget spent reward seeds mean_dps mean_effective_hps hp mana healing spell_damage haste deaths kills greater_healing light_healing wizard_nuke'.split())
for prefix,budget in [('',0),('aa-',200)]:
 for p,name in enumerate(names,1):
  controls={}
  for a in [0,1]:
   dps=[];hps=[];outcomes=[]
   trials=12 if budget and p in (1,2,3,12) else 3
   for seed in range(1,trials+1):
    stem=root/f'{prefix}{p}-{a}-{seed}'
    x=json.loads(stem.with_suffix('.json').read_bytes())
    i=json.loads(stem.with_suffix('.in').read_bytes());b=x['builds'][0];e=x['encounter']
    gear=i['builds'][0]['equipment']
    assert [(k['slot'],k['id']) for k in sorted(gear,key=lambda k:k['slot'])]==sorted((k['slot'],k['id']) for k in b['equipped_items'])
    for item in gear:
     if item['slot'] in ([12] if p==7 else [13,14]):item['id']-=800000*a
    assert controls.setdefault(seed,i)==i
    assert b['aa_budget']==budget and b['aa_spent']<=budget and e['npc_id']==32040
    t=e['elapsed_ms']/1000
    damage=sum(max(0,h['hp_before']-max(0,h['hp_after'])) for h in e['damage_ledger'] if h['depth']==0 and h['source']==e['player_entity_id'])
    assert damage>0
    dps.append(round(damage/t,1));hps.append(sum(h['healed'] for h in e['player_ledger']['healing'])/t);outcomes.append(e['result'])
   direct=json.loads((root/f'{prefix}direct{a}.json').read_bytes())['builds'][p-1]
   assert direct['profile']==b['profile'] and direct['hp']==b['hp'] and direct['mana']==b['mana']
   spells=[]
   for probe in direct['spell_probes']:
    outcomes_by_spell=probe['outcomes']
    assert sum(k['count'] for k in outcomes_by_spell)==10000
    spells.append(round(sum(k['count']*k['amount'] for k in outcomes_by_spell)/10000,1))
   w.writerow([name,budget,b['aa_spent'],['original','ascended'][a],trials,round(statistics.mean(dps),1),round(statistics.mean(hps),1),*[b[k] for k in ['hp','mana','heal_amount','spell_damage','haste']],outcomes.count('player_death'),outcomes.count('npc_death'),*spells, *([''] if len(spells)==2 else [])])
