"""Prepare paired pre-boss native arena inputs, retaining legal acquisition receipts."""
import collections
import gzip
import importlib.util
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
ROOT=BASE.parents[2]
sys.path.insert(0,str(BASE));sys.path.insert(0,str(ROOT/'tools'))
import profiles
from aa_tbs_policy import compile_policy

def select(classes,budget,frontal=False):
    cfg=json.loads((ROOT/'config/aa-policy.json').read_bytes());catalog=json.loads(gzip.decompress((ROOT/cfg['catalog']).read_bytes()))
    allowed=compile_policy(catalog,cfg);by={(r['ability_id'],r['ordinal']):r for r in allowed};ranks={r['id']:r for r in catalog['aa_ranks']}
    owned=collections.Counter();selected=[];spent=0;mask=sum(1<<(c-1) for c in classes)
    def buy(a,n):
        nonlocal spent
        if owned[a]>=n:return True
        r=by.get((a,n))
        if not r or not r['classes']&mask:return False
        if n>1 and not buy(a,n-1):return False
        for dep,count in r['prereqs'].items():
            if a==150 and dep==26 and mask&16942:continue
            if not buy(dep,count):return False
        cost=ranks[r['rank_id']]['cost']
        if spent+cost>budget:return False
        selected.append(r['rank_id']);spent+=cost;owned[a]=n;return True
    priority=((28,3),(33,3),(34,3),(150,3),(23,3),(114,6),(397,3),(18,9),(19,6),(215,6),(358,6),(120,1),(435,3)) if 12 in classes else (
        (410,2),(206,6),(124,1),(281,9),(3820,3),(891,3),(28,3),(33,3),(34,3),(150,3),(30,6),(189,6),(18,9),(19,6),(120,1),(435,3))
    if frontal:
        assert 9 in classes
        priority=((124,1),(790,9),(281,3),(3820,3),(891,3),(28,3),(33,3),(34,3),(150,3),(30,6),(189,6),(18,9),(19,6),(120,1),(435,3))
    for a,n in priority:
        buy(a,n)
    return selected,spent

def focused_gear(data,classes,role):
    gear,proof=profiles.gear(data,classes,50,False,role,3)
    items,routes=profiles.pool(data,50,False);mask=sum(1<<(c-1) for c in classes)
    pool=[items[b+600000] for b in routes if b+600000 in items]
    extra=json.loads(gzip.decompress((BASE/'equipment-paths.json.gz').read_bytes()))
    review=json.loads((BASE/'equipment-paths-review.json').read_bytes())
    crafted={r['id']:r for r in extra['items'] if r['id'] in (614642,614663,614667)}
    assert len(crafted)==3 and all(review['families'][str(i%200000)]['acquisition_verified'] for i in crafted)
    items.update(crafted);pool.extend(crafted.values())
    pool=[r for r in pool if r['classes']&mask and r['races']&1 and not r['deity'] and r['reqlevel']<=50 and r['reclevel']<=50]
    def score(r):
        return r['hp']+r['ac']*3+r['mana']*.5+(r['aint']+r['awis'])*3+(r['healamt']+r['spelldmg'])*4
    if role=='caster':
        # Rebalance jewelry/body for both held healer and caster, preserving weapon slots.
        for old in gear:
            if old[0] in (13,14):continue
            alternatives=[r for r in pool if r['slots']&(1<<old[0]) and not(r['loregroup']==-1 and any(v[1]==r['id'] for v in gear if v!=old)) and not(r['loregroup']>0 and any(items[v[1]]['loregroup']==r['loregroup'] for v in gear if v!=old))]
            if alternatives:old[1]=max(alternatives,key=lambda r:(score(r),-r['id']))['id']
    # Explicit earned focuses, all actual currently gated stock drops.
    protected=set()
    for focus in ((2340,2341,2347,2344) if role=='caster' else (2340,2347,2344)):
        existing=[r for r in gear if items[r[1]]['focuseffect']==focus]
        if existing:protected.add(existing[0][0]);continue
        choices=[]
        for r in pool:
            if r['focuseffect']!=focus:continue
            for old in gear:
                slot=old[0]
                if slot in protected or slot in (13,14) or not r['slots']&(1<<slot):continue
                if focus==2340 and slot in (15,16):continue # reserve two rings for healing/mana
                remaining=[items[v[1]] for v in gear if v[0]!=slot]
                if r['loregroup']==-1 and any(x['id']==r['id'] for x in remaining):continue
                if r['loregroup']>0 and any(x['loregroup']==r['loregroup'] for x in remaining):continue
                choices.append((score(r)-score(items[old[1]]),-r['id'],slot,r))
        assert choices,('No current legal focus',classes,focus)
        _,_,slot,row=max(choices,key=lambda x:x[:3]);next(r for r in gear if r[0]==slot)[1]=row['id'];protected.add(slot)
    proof=[dict(slot=s,item=i,name=items[i]['Name'],source=(min(routes[i%200000],key=lambda r:(r['npc_level'],r['npc'])) if i%200000 in routes else
            dict(kind='verified_crafted_jewelry',review='equipment-paths-review.json',family=i%200000,**review['families'][str(i%200000)]))) for s,i,aug in gear]
    return gear,proof

def main():
    data=json.loads(gzip.decompress((BASE/'production.json.gz').read_bytes()))
    policy=json.loads((BASE/'item-policy.json').read_bytes())['policy']
    rules=[[r['rule_name'],r['rule_value']] for r in data['rules'] if r['ruleset_id']==1]
    source=json.loads((BASE/'profiles.json').read_bytes())
    war=next(r for r in source if r['classes']==[1,7])
    pal=next(r for r in source if r['classes']==[3,1])
    templates=[('wpm',[1,3,7],'war-pal-mnk','healer',war,[312],[15,17]),
               ('caster_heal',[1,2,12],'war-clr-wiz','caster',war,[67,314,20],[9,17]),
               ('palwar',[3,1],'pal-war','healer',pal,[312],[15,17]),
               ('palwar',[1,3,9],'war-pal-rog','healer',war,[312],[15,17])]
    cases=[];membership=[]
    for index,(controller,classes,name,role,creation,buffs,heals) in enumerate(templates,926001):
        gear,proof=focused_gear(data,classes,role)
        if 9 in classes:
            items,routes=profiles.pool(data,50,False);mask=sum(1<<(c-1) for c in classes)
            eligible=[items[b+600000] for b in routes if b+600000 in items]
            eligible=[r for r in eligible if r['classes']&mask and r['races']&1 and not r['deity'] and r['reqlevel']<=50 and r['reclevel']<=50]
            for slot,types in ((13,{2}),(14,{0,2,3})):
                choices=[r for r in eligible if r['itemtype'] in types and r['slots']&(1<<slot) and r['damage']>0 and not(r['loregroup']==-1 and any(v[1]==r['id'] for v in gear if v[0]!=slot))]
                row=max(choices,key=lambda r:(r['damage']/max(1,r['delay']),-r['id']))
                next(r for r in gear if r[0]==slot)[1]=row['id']
                proof=[r for r in proof if r['slot']!=slot]+[dict(slot=slot,item=row['id'],name=row['Name'],source=min(routes[row['id']%200000],key=lambda r:(r['npc_level'],r['npc'])))]
        # All inputs are pre-raid acquisition: exclude each tested boss's own
        # reward, even if another route makes the same family theoretically legal.
        boss_items={r['item'] for r in data['routes'] if r['npc'] in (32040,73057,72003,76007,71065)}
        assert not any(item%200000 in boss_items for slot,item,augs in gear),'Circular boss-reward fixture'
        membership.append(dict(character_id=index,classes=classes))
        for budget in (0,200):
            ranks,spent=select(classes,budget)
            for npc in (32040,72003,76007,71065):
                for heal in heals:
                    for seed in range(1,6):
                        for after in (False,True):
                            stem=f'{name}-npc{npc}-heal{heal}-aa{budget}-seed{seed}-'+('after' if after else 'before')
                            build=dict(profile=name,tier='Pre-raid Ascended stock',classes=classes,level=50,race=1,
                                       deity=creation['deity'],creation=creation['base_stats'],test_character_id=index,
                                       equipment=[dict(slot=s,id=i,augments=[dict(socket=k,id=a) for k,a in enumerate(aug) if a]) for s,i,aug in gear],
                                       aa_budget=spent,aa_rank_ids=ranks,item_policy={k:{'stats':v} for k,v in policy.items()} if after else {})
                            case=dict(builds=[build],rules=rules,export_equipment=True,encounter=dict(combat_policy=controller,
                                      duration_ms=300000,npc_id=npc,npc_position=[-871,-1395,104.879997,45],return_to_melee=True,
                                      melee_specials=True,heal_spell=heal,preparation=dict(spell_ids=buffs,recover=True)))
                            cases.append(dict(id=stem,seed=seed,after=after,aa_requested_budget=budget,aa_spent=spent,
                                              input=case,provenance=proof))
    (HERE/'cases.json.gz').write_bytes(gzip.compress(json.dumps(cases,separators=(',',':')).encode(),mtime=0))
    (HERE/'membership.json').write_text(json.dumps(membership,indent=2)+'\n')
    print(json.dumps(dict(cases=len(cases),memberships=len(membership),aa_spent=sorted({c['aa_spent'] for c in cases}))))

if __name__=='__main__':main()
