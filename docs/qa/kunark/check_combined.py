import csv,json,sys
from pathlib import Path
from collections import Counter

classes={7:'Monk',6:'Druid',10:'Shaman',11:'Necromancer',12:'Wizard',13:'Magician',14:'Enchanter'}
bosses={108509:'Silverwing',108510:'Phara Dar',108511:'Xygoz',108512:'Druushk',108513:'Nexona',108517:'Hoshkar'}
plans={'combinedruns':{13:1661,7:600,6:671,10:510,11:1613,12:1640,14:71},'altcombo':{6:1607,10:1586,13:1663,14:1698}}
plans['slowcombo']={10:1586,14:71}
rows=[]
for folder in sys.argv[1:]:
    for i,mode in plans[folder].items():
        for boss in bosses:
            for seed in range(1,4):
                f=Path(folder)/f'combo-{mode}-{i}-2-{boss}-{seed}-9.json'
                x=json.loads(f.read_bytes())
                e=x['encounter']
                assert x['builds'][0]['aa_spent']==200 and e['stunAA']==75
                assert e['npc_id']==boss and e['initial_state']['npc_engaged'] and e['initial_state']['npc_ai']
                tr=e['trace']
                end=e['elapsed_ms']
                assert end<=900000 and (end==900000 or e['result'] in ['player_death','npc_death'])
                starts=Counter(v['spell'] for v in e['attempts'] if v['accepted'])
                dmg=Counter()
                for v in e['damage_ledger']:
                    if not v['depth'] and 0<v['ms']<=end:
                        key=v['spell'] if v['source']==e['player_entity_id'] else 'other'
                        dmg[key]+=max(0,v['hp_before']-max(0,v['hp_after']))
                sec=end/1000
                hp=max(0,tr[-1]['npc_hp'])
                # A terminal DoT can precede a final regen sample. Require lethal ledger evidence.
                if hp and e['result']=='npc_death':
                    hit=e['damage_ledger'][-1]
                    assert hit['ms']==end and hit['hp_after']<=0 and hit['hp_before']<=hit['requested']
                    hp=0
                assert (hp==0)==(e['result']=='npc_death')
                rows.append(dict(plan=folder,profile=classes[i],primary=mode if i!=7 else 0,boss=bosses[boss],seed=seed,result=e['result'],
                    seconds=sec,left_pct=round(100*hp/tr[0]['npc_hp'],1),mana=tr[-1]['player_mana'],
                    dps=round(sum(dmg.values())/sec,1),net=round((tr[0]['npc_hp']-hp)/sec,1),
                    melee=dmg[65535],direct=dmg[mode],dots=sum(dmg[k] for k in (1590,1620,1601)),
                    pet=dmg['other'],cure=starts[96],superior=starts[9],remedy=starts[1518]))
        group=rows[-18:]
        print(classes[i],mode,*[sum(r['result']=='npc_death' for r in group if r['boss']==k) for k in bosses.values()],sum(r['result']=='player_death' for r in group),sum(r['pet'] for r in group),sum(r['dots'] for r in group),flush=True)
        assert i==7 or sum(r['direct'] for r in group)>0
        if i==13:assert sum(r['pet'] for r in group)>0
        if mode in (671,1607,1613,510):assert sum(r['dots'] for r in group)>0
with open('combined.csv','w',newline='') as out:
    w=csv.DictWriter(out,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
