"""Prepare native rounding comparisons; private worn inventory stays local-only."""
import copy,gzip,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
ART=Path('E:/EQ_Local_Dev/artifacts/stat-rounding-20261205/balance')
sys.path.insert(0,str(ROOT/'tools'));import item_stat_rounding as policy
OLD=ROOT/'docs/balance/classic-20261204'
def read(p):
    raw=p.read_bytes();return json.loads(gzip.decompress(raw) if p.suffix=='.gz' else raw)
def main():
    ART.mkdir(parents=True,exist_ok=True)
    catalog=read(HERE.parent/'catalog.json.gz');items={r['id']:r for r in catalog['items']}
    native=read(OLD/'native/input.json');aug=read(OLD/'native/augment-input.json')
    selected=('ordinary-palwar','pre_raid-palwar','raid-palwar','raid-cleric_war')
    pressure=[copy.deepcopy(c) for c in native['cases'] if c['id'].split('-aa')[0] in selected]
    pressure += [copy.deepcopy(c) for c in aug['cases'] if c['id'].startswith('aug-healing-1-raid-palwar')]
    private=read(Path('E:/EQ_Local_Dev/_worktrees/classic-balance-20261204/artifacts/classic-balance-20261204/palwar-rounding-live.json'))
    worn=[[int(r['slot']),int(r['id']),r['augs']] for r in private['inventory'] if 0<=int(r['slot'])<=22 and (int(r['slot'])!=21 or items[int(r['id'])]['slots']&(1<<21))]
    # Training-only Power Source occupancy is legal but does not grant item
    # stats (current bonuses.cpp). Exclude it from the stat-bearing equipment.
    assert len(worn)==21 and all(isinstance(r[2],list) for r in worn)
    assert all(not any(aa) and all(items[i][f]==0 for f in policy.FIELDS) for s,i,aa in worn if s==22) # Full melee-only harness omits zero-stat ammo.
    for c in native['cases']:
        if c['id'].startswith('raid-palwar-'):
            c=copy.deepcopy(c);c.update(id='observed-worn-'+c['id'],slots=worn,character_id=928100,exact_sockets=True)
            pressure.append(c)
    melee_source=read(OLD/'melee/input.json')
    melee=[copy.deepcopy(c) for c in melee_source['melee_cases'] if c['id'].split('-aa')[0] in ('ordinary-palwar-shield','raid-palwar-shield','raid-war_monk-dual','raid-rogue_war-piercing')]
    for c in melee_source['melee_cases']:
        if c['id'].startswith('raid-palwar-shield-'):
            c=copy.deepcopy(c);c.update(id='observed-worn-'+c['id'],slots=worn,character_id=928100,skills=[],exact_sockets=True)
            melee.append(c)
    full_source=read(OLD/'melee/full/cases.json.gz')
    full=[copy.deepcopy(c) for c in full_source if not c['after'] and c['aa_requested_budget']==200 and c['input']['encounter']['npc_id']==32040 and c['input']['encounter']['combat_policy'] in ('wpm','caster_heal','palwar') and c['id'].split('-npc')[0]!='war-pal-rog']
    for c in list(full):
        if c['id'].startswith('pal-war-'):
            c=copy.deepcopy(c);c['id']='observed-worn-'+c['id'];b=c['input']['builds'][0]
            b.update(test_character_id=928100,equipment=[dict(slot=s,id=i,augments=[dict(socket=k,id=a) for k,a in enumerate(aa) if a]) for s,i,aa in worn if s!=22])
            c['provenance']=[];full.append(c)
    for c in full:c['input']['builds'][0]['item_policy']={}
    members={};used=set()
    for c in pressure+melee:
        members[c['character_id']]=c['classes']
        for _,i,aa in c['slots']:used.add(i);used.update(a for a in aa if a)
    for c in full:
        b=c['input']['builds'][0];members[b['test_character_id']]=b['classes']
        for r in b['equipment']:used.add(r['id']);used.update(a['id'] for a in r['augments'])
    vectors={str(i):{arm:{f:row[f] for f in sorted(policy.FIELDS)} for arm,row in [('before',items[i]),('after',policy.apply(items[i]))]} for i in sorted(used)}
    for i,v in vectors.items():
        assert all(v['after'][f]>=x for f,x in v['before'].items())
        assert all(v['after'][f]==x for f,x in v['before'].items() if x<=0 or (f in policy.PRIMARY and x>=126))
    output=dict(rules=native['rules'],pressure=pressure,melee=melee,full=full,members=members,vectors=vectors,
                private_scope='Local-only observed worn item definitions on synthetic legal Human PAL/WAR; not actual player AA, creation or per-instance custom/attunement bonuses',
                catalog_sha256=hashlib.sha256((HERE.parent/'catalog.json.gz').read_bytes()).hexdigest())
    (ART/'input.json').write_text(json.dumps(output,separators=(',',':')))
    public=dict(pressure_cases=len(pressure),melee_cases=len(melee),full_cases=len(full),tested_definitions=len(used),catalog_sha256=output['catalog_sha256'],
                scope=output['private_scope'],observed_worn_slots=len(worn),training_only_power_source_slots_excluded=1,observed_worn_with_instance_data=sum(bool(r['has_custom']) for r in private['inventory'] if 0<=int(r['slot'])<=22))
    (HERE/'scope.json').write_text(json.dumps(public,indent=2)+'\n');print(json.dumps(public))
if __name__=='__main__':main()
