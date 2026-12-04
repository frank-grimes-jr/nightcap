"""Reproducible progression loadouts from freshly gated Classic drop routes.

Conservative acquisition model, not an optimal build solver: no seasonal,
conditional, quest-only or custom routes, no augments in this first cohort.
"""
import collections
import gzip
import importlib.util
import json
import sys
from pathlib import Path
from item_policy import route_reason

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from aa_tbs_policy import compile_policy
from thj_stock_scaling import stock, EPICS
spec = importlib.util.spec_from_file_location('route_audit', ROOT/'docs/items/classic-equipment-paths/analyze.py')
routes_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(routes_module)
RAID_ZONES = {'fearplane', 'hateplane', 'hateplaneb', 'airplane'}
RAID_NPCS = {32040, 73057, 72003, 76007, 71065}
SLOTS = (13,14,17,18,19,2,7,12,6,8,9,10,1,4,3,5,11,15,16,20)
POOL_CACHE = {}
# Human creation base plus allocated points, captured from current creation rows.
CREATION = {
    1: (396, (85,110,75,80,75,75,75)),
    2: (207, (80,85,75,75,75,110,75)),
    3: (207, (85,100,75,75,75,80,85)),
    6: (207, (75,90,75,75,75,110,75)),
    9: (396, (100,75,90,85,75,75,75)),
    12: (396, (75,90,75,75,110,75,75)),
}

def pool(data, level, raid):
    key=(id(data),level,raid)
    if key in POOL_CACHE:return POOL_CACHE[key]
    items = {r['id']:r for r in data['items']}
    zones={r['short_name']:r for r in data['zones']}
    enabled={r['flag_name'] for r in data['content_flags'] if r['enabled']}
    routes = [r for r in data['routes']
              if route_reason(r,zones,enabled) is None and r['trivial_min_level']<=level
              and r['item'] in stock() and r['item'] not in EPICS
              and 'fabled' not in r['item_name'].lower()
              and 'fabled' not in r['npc_name'].lower()
              and r['npc_level'] <= (65 if raid else level + 2)
              and (raid or r['zone'] not in RAID_ZONES and r['npc'] not in RAID_NPCS)]
    by = collections.defaultdict(list)
    for r in routes:
        by[r['item']].append(r)
    POOL_CACHE[key]=(items,by)
    return items, by

def gear(data, classes, level, raid, role, tier):
    items, routes = pool(data, level, raid)
    mask = sum(1 << (c-1) for c in classes)
    available = [items[b+200000*tier] for b in routes if b+200000*tier in items]
    available = [r for r in available if r['classes']&mask and r['races']&1 and
                 not r['deity'] and r['reqlevel']<=level and r['reclevel']<=level]
    used, lore, result, provenance = set(), set(), [], []
    def score(r):
        defense = r['hp']+r['ac']*6+r['asta']*3
        if role=='caster': return defense*.25+r['mana']+r['aint']*4+r['spelldmg']*5
        if role=='melee': return defense+r['astr']*3+r['heroic_str']*8+r['attack']*2+r['haste']*8
        return defense+r['mana']*.6+r['awis']*4+r['healamt']*5
    for slot in SLOTS:
        candidates = [r for r in available if r['slots']&(1<<slot) and
                      not(r['loregroup']==-1 and r['id'] in used) and
                      not(r['loregroup']>0 and r['loregroup'] in lore)]
        if slot==13:
            candidates=[r for r in candidates if r['itemtype'] in (0,2,3)]
        if slot==14:
            candidates=[r for r in candidates if r['itemtype']==8]
        if not candidates: continue
        if slot==13 and role!='caster':
            row=max(candidates,key=lambda r:(r['damage']/max(1,r['delay']),score(r),-r['id']))
        else: row=max(candidates,key=lambda r:(score(r),-r['id']))
        used.add(row['id']);lore.add(row['loregroup'])
        result.append([slot,row['id'],[]])
        route=min(routes[row['id']%200000],key=lambda r:(r['npc_level'],r['npc']))
        provenance.append(dict(slot=slot,item=row['id'],name=row['Name'],source=route))
    return sorted(result), provenance

def aa_selection(classes,budget):
    cfg=json.loads((ROOT/'config/aa-policy.json').read_bytes())
    catalog=json.loads(gzip.decompress((ROOT/cfg['catalog']).read_bytes()))
    allowed=compile_policy(catalog,cfg); ranks={r['id']:r for r in catalog['aa_ranks']}
    by={(r['ability_id'],r['ordinal']):r for r in allowed}
    mask=sum(1<<(c-1) for c in classes); owned=collections.Counter(); selected=[];spent=0
    def buy(a,n):
        nonlocal spent
        if owned[a]>=n:return True
        row=by.get((a,n))
        if not row or not row['classes']&mask:return False
        if n>1 and not buy(a,n-1):return False
        for dep,count in row['prereqs'].items():
            if a==150 and dep==26 and mask&16942:continue
            if not buy(dep,count):return False
        cost=ranks[row['rank_id']]['cost']
        if spent+cost>budget:return False
        selected.append(row['rank_id']);owned[a]=n;spent+=cost;return True
    for a,n in ((28,3),(33,3),(34,3),(150,3),(18,9),(19,6),(120,1),(435,3)):
        buy(a,n)
    return selected,spent

def main():
    data=json.loads(gzip.decompress((HERE/'production.json.gz').read_bytes()))
    items={r['id']:r for r in data['items']}
    profiles=[];cases=[];offense=[];character=924000
    for stage,level,raid,tier,npc,zone in [('ordinary',20,False,0,63009,63),
            ('developing',35,False,0,66011,66),('pre_raid',50,False,0,32002,32),
            ('pre_raid_ascended',50,False,3,32002,32),('raid',50,True,3,73057,73)]:
        for name,classes,role in [('palwar',[3,1],'healer'),('cleric_war',[2,1],'healer'),
                ('druid_war',[6,1],'healer'),('shaman_war',[1,10],'healer'),
                ('war_monk',[1,7],'melee'),('rogue_war',[9,1],'melee'),('wizard_war',[12,1],'caster')]:
            character+=1;slots,provenance=gear(data,classes,level,raid,role,tier)
            selected,spent=aa_selection(classes,{20:40,35:100,50:200}[level])
            ident=stage+'-'+name
            deity,values=CREATION[classes[0]]
            legal_creation={tuple(map(int,line.split('\t'))) for line in (HERE/'creation.tsv').read_text().splitlines()}
            assert (classes[0],1,deity,*values) in legal_creation
            base=dict(id=ident,level=level,classes=classes,character_id=character,slots=slots,deity=deity,
                      aa_rank_ids=selected,aa_budget=spent,channeling=min(200,level*5))
            if values:base['base_stats']=dict(zip(('str','sta','dex','agi','int','wis','cha'),values))
            profiles.append(dict(**base,role=role,stage=stage,provenance=provenance,
                item_totals={f:sum(items[r[1]][f] for r in slots) for f in
                    ('hp','mana','healamt','spelldmg','heroic_str','heroic_wis','heroic_int','attack')}))
            for aa in (False,True):
                case={**base,'id':ident+'-aa'+str(int(aa)),
                      'aa_rank_ids':selected if aa else [],'aa_budget':spent if aa else 0}
                offense.append({**case,'spells':[],'timed_melee':True})
                if role!='healer':continue
                spells=(200,17) if level==20 else (17,12) if level==35 and classes[0]==3 else (17,15)
                for spell in spells:
                    for seed in range(1,6):
                        cases.append({**case,'id':case['id']+f'-spell{spell}-seed{seed}',
                            'heal_spell':spell,'seed':seed,'npc_id':npc,'zone_id':zone,
                            'duration_ms':180000,'attackers':1,'heal_at_percent':75})
    rules=[[r['rule_name'],r['rule_value']] for r in data['rules'] if r['ruleset_id']==1]
    output=dict(rules=rules,policy={},cases=cases,defense_cases=[],offense_cases=offense)
    (HERE/'profiles.json').write_text(json.dumps(profiles,indent=2)+'\n')
    (HERE/'baseline-input.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(dict(profiles=len(profiles),healing_cases=len(cases),offense_cases=len(offense),
                        palwar=[{k:p[k] for k in ('id','item_totals')} for p in profiles if p['classes']==[3,1]])))

if __name__=='__main__':main()
