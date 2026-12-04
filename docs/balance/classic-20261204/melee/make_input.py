"""Current gated stock melee cohorts; no item/rule/AA writes."""
import argparse
import collections
import copy
import gzip
import importlib.util
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
ROOT=BASE.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
sys.path.insert(0,str(BASE))
from aa_tbs_policy import compile_policy
spec=importlib.util.spec_from_file_location('current_profiles',BASE/'profiles.py')
profiles=importlib.util.module_from_spec(spec);spec.loader.exec_module(profiles)

def aa_selection(classes,budget):
    cfg=json.loads((ROOT/'config/aa-policy.json').read_bytes())
    catalog=json.loads(gzip.decompress((ROOT/cfg['catalog']).read_bytes()))
    allowed=compile_policy(catalog,cfg);ranks={r['id']:r for r in catalog['aa_ranks']}
    by={(r['ability_id'],r['ordinal']):r for r in allowed}
    mask=sum(1<<(c-1) for c in classes);owned=collections.Counter();selected=[];spent=0
    def buy(ability,ordinal):
        nonlocal spent
        if owned[ability]>=ordinal:return True
        row=by.get((ability,ordinal))
        if not row or not row['classes']&mask:return False
        if ordinal>1 and not buy(ability,ordinal-1):return False
        for dep,count in row['prereqs'].items():
            if not buy(dep,count):return False
        cost=ranks[row['rank_id']]['cost']
        if spent+cost>budget:return False
        selected.append(row['rank_id']);owned[ability]=ordinal;spent+=cost;return True
    # Explicit offensive pool, not every available AA or an invented budget fill.
    for ability,ordinal in ((410,2),(206,6),(82,3),(878,1),(281,9),(30,6),(310,3),(311,3),(81,1),(189,6)):
        buy(ability,ordinal)
    return selected,spent

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--policy',type=Path);ap.add_argument('--seeds',type=int,default=5)
    args=ap.parse_args();assert 1<=args.seeds<=20
    data=json.loads(gzip.decompress((BASE/'production.json.gz').read_bytes()))
    parent=json.loads((BASE/'profiles.json').read_bytes())
    allitems={r['id']:r for r in data['items']}
    built=[];cases=[];character=925000
    for original in parent:
        if original['classes'] not in ([3,1],[1,7],[9,1]):continue
        name=original['id'].removeprefix(original['stage']+'-')
        variants={'palwar':['shield','twohand'],'war_monk':['dual','twohand'],'rogue_war':['piercing']}[name]
        for variant in variants:
            built.append(build(data,original,variant,allitems))
        if name=='war_monk':
            for role,classes,variant in [('ranger_war',[4,1],'bow'),('war_berserker',[1,16],'twohand')]:
                copyprofile=copy.deepcopy(original);copyprofile['classes']=classes
                if classes[0]==4:
                    copyprofile['deity']=207
                    copyprofile['base_stats']=dict(zip(('str','sta','dex','agi','int','wis','cha'),(80,85,95,85,75,80,75)))
                copyprofile['id']=original['stage']+'-'+role
                copyprofile['slots'],copyprofile['provenance']=profiles.gear(data,classes,original['level'],original['stage']=='raid','melee',3 if original['stage'] in ('raid','pre_raid_ascended') else 0)
                built.append(build(data,copyprofile,variant,allitems))
    for profile in built:
        character+=1;profile['character_id']=character
        selected,spent=aa_selection(profile['classes'],40 if profile['level']==20 else 100 if profile['level']==35 else 200)
        profile['aa_rank_ids']=selected;profile['aa_budget']=spent
        for aa in (False,True):
            for seed in range(1,args.seeds+1):
                case={k:copy.deepcopy(v) for k,v in profile.items() if k not in ('provenance','item_totals')}
                case.update(id=profile['id']+'-aa'+str(int(aa))+'-seed'+str(seed),seed=seed,duration_ms=120000,
                            aa_rank_ids=selected if aa else [],aa_budget=spent if aa else 0,npc_id=(63009 if profile['stage']=='ordinary' else 66011 if profile['stage']=='developing' else 32002))
                cases.append(case)
    rawpolicy=json.loads(args.policy.read_bytes()) if args.policy else {}
    policy={k:(v if 'stats' in v else {'stats':v}) for k,v in rawpolicy.get('policy',rawpolicy).items()}
    rules=[[r['rule_name'],r['rule_value']] for r in data['rules'] if r['ruleset_id']==1]
    out=dict(rules=rules,policy=policy,cases=[],melee_cases=cases)
    (HERE/'profiles.json').write_text(json.dumps(built,indent=2)+'\n')
    (HERE/'input.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(profiles=len(built),cases=len(cases),aa_spent=sorted({p['aa_budget'] for p in built}))))

def build(data,original,variant,allitems):
    c=copy.deepcopy(original);c['id']+='-'+variant
    level=c['level'];raid=c['stage']=='raid';tier=3 if c['stage'] in ('raid','pre_raid_ascended') else 0
    items,routes=profiles.pool(data,level,raid)
    mask=sum(1<<(x-1) for x in c['classes'])
    pool=[items[b+200000*tier] for b in routes if b+200000*tier in items]
    pool=[r for r in pool if r['classes']&mask and r['races']&1 and not r['deity'] and r['reqlevel']<=level and r['reclevel']<=level]
    replaced={13,14} if variant!='shield' else set()
    if variant=='bow':replaced={11,22}
    c['slots']=[r for r in c['slots'] if r[0] not in replaced]
    c['provenance']=[r for r in c['provenance'] if r['slot'] not in replaced]
    used={r[1] for r in c['slots']};lores={items[x]['loregroup'] for x in used if items[x]['loregroup']>0}
    def choose(slot,types,normal=False):
        choices=pool if not normal else [items[b] for b in routes]
        choices=[r for r in choices if r['slots']&(1<<slot) and r['itemtype'] in types and r['damage']>0 and
                 not(r['loregroup']==-1 and r['id'] in used) and not(r['loregroup']>0 and r['loregroup'] in lores)]
        assert choices,(c['id'],slot,types)
        r=max(choices,key=lambda r:(r['damage']/max(1,r['delay']),r['heroic_str'],r['hp'],-r['id']))
        used.add(r['id']);lores.add(r['loregroup']);c['slots'].append([slot,r['id'],[]])
        c['provenance'].append(dict(slot=slot,item=r['id'],name=r['Name'],source=min(routes[r['id']%200000],key=lambda x:(x['npc_level'],x['npc']))))
    if variant=='twohand':choose(13,{1,4,35})
    if variant=='dual':choose(13,{0,2,3});choose(14,{0,2,3})
    if variant=='piercing':choose(13,{2});choose(14,{0,2,3})
    if variant=='bow':
        choose(11,{5})
        # Plain ammunition is outside the equipment stock pin. Use its observed
        # current Classic aqua-goblin drop, with all route gates still applied.
        arrow=items[8005]
        arrow_routes=[r for r in profiles.routes_module.active(data) if r['item']==8005 and r['npc_level']<=level+2]
        assert arrow_routes and arrow['itemtype']==27 and arrow['damage']==1 and arrow['slots']&(1<<22)
        c['slots'].append([22,8005,[]])
        c['provenance'].append(dict(slot=22,item=8005,name=arrow['Name'],source=min(arrow_routes,key=lambda r:(r['npc_level'],r['npc']))))
    c['slots'].sort()
    c['weapons']=variant!='bow';c['bow']=variant=='bow';c['behind']=variant=='piercing'
    c['skills']=([skill for skill,minlevel in ((26,30),(38,5),(52,10),(23,20),(21,25),(30,1)) if level>=minlevel] if 7 in c['classes'] else
                 [8] if 9 in c['classes'] else [74] if 16 in c['classes'] else [10] if variant=='shield' else [])
    c['item_totals']={field:sum(allitems[r[1]][field] for r in c['slots']) for field in ('hp','mana','healamt','spelldmg','heroic_str','heroic_dex','attack')}
    return c

if __name__=='__main__':main()
