"""Current-AA actual native paired diagnostics, disposable public fixture only."""
import argparse,copy,gzip,hashlib,json,os,shutil,subprocess
from pathlib import Path
R=Path('/tmp/nightcap-balance-current-aa-rounding-20261205')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
cfg=json.loads((R/'eqemu_config.json').read_bytes())['server'];db=cfg['database']
assert db['host']=='nightcap-current-aa-db-20261205' and db['db']=='peq' and db['username']=='balance_rounding'
assert cfg['auto_database_updates']=='false' and 'content_database' not in cfg
def sql(q):
    p=subprocess.run(['mariadb','-h',db['host'],'-u',db['username'],'-NBr',db['db']],input=q,text=True,capture_output=True,env=dict(os.environ,MYSQL_PWD=db['password']))
    if p.returncode:raise RuntimeError(p.stderr[-800:])
    return p.stdout
def native(name,value,seed=1):
    dest=R/'results';dest.mkdir(exist_ok=True)
    source=R/'case-input.json';out=R/'case-output.json';source.write_text(json.dumps(value));shutil.copy2(source,dest/(name+'.input.json'))
    for b in value['builds']:sql('DELETE FROM timers WHERE char_id='+str(b['test_character_id'])+';')
    with (dest/(name+'.log')).open('wb') as f:
        p=subprocess.run([str(R/'zone'),'tests:balance',str(source),str(out)],cwd=R,env=dict(os.environ,NIGHTCAP_BALANCE_RNG_SEED=str(seed)),stdout=f,stderr=subprocess.STDOUT,timeout=300)
    assert p.returncode==0,'Native diagnostic failed: '+name
    shutil.copy2(out,dest/(name+'.json'));return json.loads(out.read_bytes())
def ranks(catalog,budget):
    # Current native-eligible catalog; deterministic priority of the interactions
    # under study, then other legal abilities. Native Purchase rechecks every rank.
    owned={};selected=[];spent=0;pool=[r for r in catalog if not r['grant_only']]
    priorities={625:0,300:1,516:2};required={625:3,300:6,516:5}
    # Prerequisite closure must share its dependent's priority; otherwise an
    # affordable requested interaction can be starved by unrelated purchases.
    changed=True
    while changed:
        changed=False
        for r in pool:
            if r['ability_id'] not in priorities or r['rank']>required[r['ability_id']]:continue
            for p in r['prereqs']:
                priority=priorities[r['ability_id']]
                if priorities.get(p['ability_id'],99)>priority:
                    priorities[p['ability_id']]=priority;changed=True
                if required.get(p['ability_id'],0)<p['ranks']:
                    required[p['ability_id']]=p['ranks'];changed=True
    while True:
        options=[r for r in pool if r['rank']==owned.get(r['ability_id'],0)+1 and spent+r['cost']<=budget and all(owned.get(p['ability_id'],0)>=p['ranks'] for p in r['prereqs'])]
        if not options:break
        r=min(options,key=lambda r:(priorities.get(r['ability_id'],10) if r['rank']<=required.get(r['ability_id'],0) else 10,r['ability_id'],r['rank']))
        selected.append(r['rank_id']);spent+=r['cost'];owned[r['ability_id']]=r['rank'];pool.remove(r)
    return selected,spent
def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['cache','catalog','matrix','reset']);a=ap.parse_args()
    assert sql('SELECT COUNT(*) FROM account;SELECT COUNT(*) FROM character_data;SELECT COUNT(*) FROM inventory;SELECT COUNT(*) FROM spawn2;').splitlines()==['0']*4
    inp=json.loads((R/'inputs.json').read_bytes())
    for b in inp['builds']:
        cl=b['classes'];ident=b['test_character_id'];assert 926990<ident<927000
        sql(f'INSERT INTO character_multiclass(character_id,class2,class3) VALUES({ident},{cl[1]},{cl[2] if len(cl)>2 else 0}) ON DUPLICATE KEY UPDATE class2=VALUES(class2),class3=VALUES(class3);')
    loader=R/'shared_memory';assert sha(loader)=='255d385170a6c13f6f646c680e4993e653cec3db12f348a505d153b60cca5e9c'
    def cache(name):
        with (R/(name+'-cache.log')).open('wb') as f:p=subprocess.run([str(loader)],cwd=R,stdout=f,stderr=subprocess.STDOUT,timeout=300)
        assert p.returncode==0,'Cache failed'
        return {p.name:sha(p) for p in (R/'shared').iterdir() if p.is_file()}
    if a.phase=='reset':
        for ident,v in inp['vectors'].items():
            actual=json.loads(sql('SELECT JSON_OBJECT('+','.join("'"+k+"',`"+k+'`' for k in v['after'])+') FROM items WHERE id='+ident+';'))
            assert actual==v['after'],'Refuse reset of unexpected fixture fields'
            sql('UPDATE items SET '+','.join('`'+k+'`='+str(x) for k,x in v['before'].items())+' WHERE id='+ident+';')
        cache('reset');return
    if a.phase=='cache':
        pins=cache('baseline');(R/'baseline-caches.json').write_text(json.dumps(pins,indent=2))
        print(json.dumps(pins),flush=True);return
    if a.phase=='catalog':
        value=native('catalog',dict(builds=inp['builds'],export_aa_catalog=True,export_equipment=True))
        for b,result in zip(inp['builds'],value['builds']):
            ids,spent=ranks(result['aa_catalog'],200);b.update(aa_budget=200,aa_rank_ids=ids)
            if 12 in b['classes']:assert 4917 in ids,'Volatile Mana Blaze rank3 missing from interaction test'
            assert 1332 in ids,'Tenacity rank6 missing from interaction test'
            if 2 in b['classes']:assert 1490 in ids,'Abundant Healing rank5 missing from interaction test'
            print(b['profile'],'budget200 selected',spent,'points',len(ids),'purchases',flush=True)
        (R/'selected.json').write_text(json.dumps(inp,indent=2));return
    inp=json.loads((R/'selected.json').read_bytes());receipts=[]
    for arm in ['before','after']:
        for ident,v in inp['vectors'].items():
            old=v['before'];actual=json.loads(sql('SELECT JSON_OBJECT('+','.join("'"+k+"',`"+k+'`' for k in old)+') FROM items WHERE id='+ident+';'))
            assert actual==old,'Current public definition differs from selected rounding baseline: '+ident
            if arm=='after':sql('UPDATE items SET '+','.join('`'+k+'`='+str(x) for k,x in v[arm].items())+' WHERE id='+ident+';')
        caches=cache(arm)
        for source in inp['builds']:
            b=copy.deepcopy(source);probes=[dict(spell_id=i) for i in [15,17]]
            if 2 in b['classes']:probes.append(dict(spell_id=9))
            if 12 in b['classes']:probes.append(dict(spell_id=732,npc_id=32040))
            b['spell_probes']=probes
            name=arm+'-'+b['profile']+'-direct';native(name,dict(builds=[b],spell_samples=10000,export_equipment=True));receipts.append(name)
            for seed in [1,2,3]:
                for mode in ['sustain','blaze'] if 12 in b['classes'] else ['sustain']:
                    build=copy.deepcopy(source);enc=copy.deepcopy(inp['encounter']);enc.update(duration_ms=120000,heal_spell=15,combat_policy='caster_heal' if 12 in b['classes'] else 'melee_heal',active_aa_policy='rounding_blaze' if mode=='blaze' else 'rounding_tenacity')
                    name=arm+'-'+b['profile']+'-'+mode+'-'+str(seed);result=native(name,dict(builds=[build],encounter=enc),seed)
                    actions=result['encounter']['activated_aa']['actions']
                    assert any(x['ability_id']==(625 if mode=='blaze' else 300) and x['started'] for x in actions),'Required AA did not activate: '+name
                    receipts.append(name)
        (R/(arm+'-caches.json')).write_text(json.dumps(caches,indent=2))
    result=dict(status='PASS',cases=receipts,count=len(receipts),diagnostic_zone_sha256=sha(R/'zone'),selected_input_sha256=sha(R/'selected.json'),scope='Three legal synthetic public loadouts; current AA engine and catalog, native purchase gates, seeded paired controller; no player acceptance or universal balance certification')
    (R/'matrix-result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=='__main__':main()
