"""SELECT-only acquisition checks in the isolated fixture; scoped quest file reads."""
import collections
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import re
import importlib.util
import item_policy as policy

HERE=Path(__file__).resolve().parent
OLD=policy.ROOT/'docs/items/classic-equipment-paths'
CONTAINER='nightcap-classic-balance-db-20261204'
DATABASE='nightcap_classic_balance_20261204'


def read(path):
    raw=path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix=='.gz' else raw)


def query(sql):
    assert sql.lstrip().upper().startswith('SELECT ')
    r=subprocess.run(['docker','exec','-i',CONTAINER,'mariadb','-uroot','-N','-B','--raw',DATABASE],
                     input=sql.encode(),capture_output=True,check=True,timeout=120)
    return [json.loads(line) for line in r.stdout.decode().splitlines()]


def table(name, columns, where):
    assert name in {'tradeskill_recipe','tradeskill_recipe_entries','merchantlist','object','spells_new','items','zone'}
    pairs=','.join("'"+c+"',`"+c+'`' for c in columns)
    return query('SELECT JSON_OBJECT('+pairs+') FROM `'+name+'` WHERE '+where)


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def quest_capture():
    """Read only reviewed public quest files from the actual running game's mounts."""
    from capture_lantern_content import SSH
    old=read(OLD/'acquisition.json.gz')
    catalog=read(policy.ROOT/'docs/items/quest-armor-catalog.json')
    paths={path for family in catalog['families'] for path in family['scripts']}
    paths.update(r['path'] for r in old['quests'] if r['path'].startswith('soltemple/'))
    paths.add('kaladimb/Priestess_Ghalea.pl')
    paths.update(('soltemple/Lord_Searfire.pl','lakerathe/Grud.pl','lakerathe/Punga.pl','lakerathe/Trug.pl'))
    paths.update('rathemtn/'+n+'.pl' for n in ('Thomas','Abigail','Marianna','David','Elisabeth','Nicholas'))
    code='PATHS='+repr(sorted(paths))+'\n'+r'''
import subprocess,json,hashlib,re
from pathlib import Path
ids=subprocess.check_output(['docker','ps','--filter','label=com.docker.compose.service=game','--format','{{.ID}}'],text=True).split()
assert len(ids)==1, 'Expected exactly one running game service'
info=json.loads(subprocess.check_output(['docker','inspect',ids[0]],text=True))[0]
candidates=[]
for m in info['Mounts']:
 if m['Type']!='bind':continue
 source=Path(m['Source'])
 for root in (source,source/'quests',source/'server/quests'):
  if (root/'southkarana/Shakrn_Meadowgreen.lua').is_file():
   candidates.append((str(root.resolve()),m['Destination']))
assert len(set(r[0] for r in candidates))==1, 'Quest bind not unambiguous'
root=Path(candidates[0][0]);rows=[]
PATHS=sorted(set(PATHS)|{str(p.relative_to(root)) for p in (root/'soltemple').glob('*') if p.suffix in ('.pl','.lua') and p.is_file()})
for p in root.rglob('*'):
 if p.is_file() and p.suffix in ('.pl','.lua'):
  text=p.read_text(errors='replace')
  if re.search(r'\b(?:19075|12302|12320)\b',text):PATHS.append(str(p.relative_to(root)))
PATHS=sorted(set(PATHS))
for name in PATHS:
 p=(root/name).resolve();assert p.is_relative_to(root)
 if not p.is_file():rows.append({'path':name,'missing':True});continue
 raw=p.read_bytes();rows.append({'path':name,'sha256':hashlib.sha256(raw).hexdigest(),'text':raw.decode('utf8')})
print(json.dumps({'container':info['Id'],'quest_root':str(root),'mount_destination':candidates[0][1],'files':rows}))
'''
    run=subprocess.run(SSH,input=code,text=True,encoding='utf8',capture_output=True,check=True,timeout=180)
    capture=json.loads(run.stdout)
    prior={r['path']:r for r in old['quests']}
    for row in capture['files']:
        expected=prior.get(row['path'])
        row['matches_reviewed_capture']=bool(expected and row.get('sha256')==expected['sha256'])
        local=policy.ROOT/'server-mods/quests'/row['path']
        row['matches_repository']=local.is_file() and row.get('sha256')==hashlib.sha256(local.read_bytes()).hexdigest()
        row['reviewed_sha256']=expected['sha256'] if expected else None
        text=re.sub(r'(?m)^\s*(?:#|--).*$', '', row.get('text',''))
        row['handin_ids']=sorted({int(x) for x in re.findall(r'\b(\d{4,6})\s*=>',text)}|{int(x) for x in re.findall(r'item\d+\s*=\s*(\d+)',text)})
        row['handin_ids']=sorted(set(row['handin_ids'])|{int(x) for x in re.findall(r'itemcount\{(\d+)\}',text)})
    report=read(HERE/'equipment-paths-review.json')
    report['quest_sources']=capture
    (HERE/'equipment-paths-review.json').write_bytes(policy.encoded(report))
    print(json.dumps({'quest_files':len(capture['files']),'matched_reviewed':sum(r['matches_reviewed_capture'] for r in capture['files']),'different':[r['path'] for r in capture['files'] if not r['matches_reviewed_capture']]}))


def refresh_leaves():
    report=read(HERE/'equipment-paths-review.json')
    ids=sorted(int(k) for k,v in report['dependencies'].items() if v['prior'] and v['prior']['kind']=='drop')
    ids=sorted(set(ids)|{i for row in report.get('quest_sources',{}).get('files',[]) for i in row['handin_ids']})
    oldaudit=read(OLD/'acquisition-audit.json.gz')
    pending=list(ids)+[16904,12312,12313,12282,12297,12306];expanded=set()
    while pending:
        ident=pending.pop()
        if ident in expanded:continue
        expanded.add(ident);prior=oldaudit['reached'].get(str(ident),{})
        if prior.get('kind')=='recipe':
            chain=oldaudit['recipes'][str(prior['recipe'])];pending+=chain['components']+[chain['container']]
        elif prior.get('kind')=='spell':pending+=prior['components']+[prior['scroll']]
    ids=sorted(expanded)
    sys.path.insert(0,str(OLD))
    spec=importlib.util.spec_from_file_location('review_component_capture',OLD/'component_capture.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    code=module.code.replace('AND i.id>0 AND i.id<200000', 'AND i.id IN ('+','.join(map(str,ids))+')')
    assert code!=module.code
    names={Path(row['path']).stem for row in report.get('quest_sources',{}).get('files',[]) if not Path(row['path']).stem.isdigit()}
    npc_ids={int(Path(row['path']).stem) for row in report.get('quest_sources',{}).get('files',[]) if Path(row['path']).stem.isdigit()}
    name_sql=','.join("'"+n.replace("'","''")+"'" for n in sorted(names))
    quest_sql="SELECT DISTINCT JSON_OBJECT("+"','.join(fields)"+")"
    # Reuse the existing public merchant-spawn projection for quest NPC bindings.
    marker="print(base64.b64encode"
    extra="quest_spawns=rows('SELECT DISTINCT JSON_OBJECT('+','.join(fields)+') FROM zone z JOIN spawn2 s ON s.zone=z.short_name AND s.version=z.version JOIN spawnentry e ON e.spawngroupID=s.spawngroupID JOIN npc_types n ON n.id=e.npcID WHERE z.expansion=0 AND z.version=0 AND (n.name IN ("+name_sql.replace("'","\\'")+") OR n.id IN ("+','.join(map(str,sorted(npc_ids or {0})))+"))')\n"
    code=code.replace(marker,extra+marker).replace('dict(routes=routes,merchant_spawns=merchants,','dict(routes=routes,merchant_spawns=merchants,quest_spawns=quest_spawns,spawn_conditions=table("spawn_conditions"),')
    import base64
    raw=base64.b64decode(module.remote(code,timeout=600).strip(),validate=True)
    (HERE/'equipment-path-routes.json.gz').write_bytes(raw)
    data=json.loads(gzip.decompress(raw));current=read(HERE/'production.json.gz')
    enabled={r['flag_name'] for r in current['content_flags'] if r['enabled']}
    zones={r['short_name']:r for r in current['zones']}
    routes=collections.defaultdict(list)
    for row in data['routes']:
        if policy.route_reason(row,zones,enabled) is None:routes[row['item']].append(row)
    merchants=collections.defaultdict(list)
    for row in data['merchant_spawns']:
        if (not row['condition'] and row['chance']>0 and row['zone'] in zones and
                zones[row['zone']]['min_status']==0 and row['zone'] not in ('arena','cshome','tutoriala','tutorialb','shadowrest') and
                policy.gate(zones[row['zone']],enabled) and all(policy.gate(row,enabled,a+'_') for a in ('s','e'))):
            merchants[row['merchant']].append(row)
    done={}
    prior_spells={r['id']:r for r in read(OLD/'craft-support.json.gz')['spells']}
    def check(ident):
        key=str(ident)
        if key in done:return done[key]
        done[key]=False
        row=report['dependencies'][key];prior=row['prior'];ev=row.get('evidence',{})
        if not prior:return False
        kind=prior['kind']
        if kind=='drop':
            ev['routes']=routes[ident];ok=bool(ev['routes'])
        elif kind=='merchant':
            ev['spawns']=merchants[prior['merchant']];ok=bool(ev['rows'] and ev['spawns'])
        elif kind=='recipe':
            kit=ev['container'];kit_ok=report['world_containers'][str(kit)]['passed'] if kit<1000 else check(kit)
            ok=report['recipes'][str(ev['recipe'])]['passed'] and kit_ok
            for child in ev['dependencies']:ok=check(child) and ok
        elif kind=='spell':
            now=ev['current'];expected=prior_spells[ev['spell']]
            ok=len(now)==1 and all(expected[k]==v for k,v in now[0].items())
            for child in ev['dependencies']:ok=check(child) and ok
        else:ok=False
        row['passed']=ok;row['evidence']=ev;done[key]=ok;return ok
    for key,row in report['families'].items():
        if row['category'] in ('crafted_armor','crafted_jewelry'):row['acquisition_verified']=check(int(key))
    report['fixture_scope']={'spawn2_rows':0,'spawnentry_rows':167422,'npc_type_rows':67725,
        'finding':'Fixture omits spawn2; fresh scoped production route JSON supplies leaf availability without spawning NPCs in the native fixture.'}
    report['current_route_capture']={'path':'equipment-path-routes.json.gz','sha256':hashlib.sha256(raw).hexdigest(),'captured_utc':data['captured_utc'],'leaf_item_ids':ids}
    for row in report.get('quest_sources',{}).get('files',[]):
        row['review_disposition']='unchanged reviewed source' if row['matches_reviewed_capture'] else 'matches current repository; Temple was absent from earlier expansion-filtered capture' if row['matches_repository'] and row['reviewed_sha256'] is None else 'needs source diff review'
    (HERE/'equipment-paths-review.json').write_bytes(policy.encoded(report))
    print(json.dumps({'verified':sum(r['acquisition_verified'] for r in report['families'].values()),'failed_leaves':[k for k,v in report['dependencies'].items() if not v['passed'] and v['prior'] and v['prior']['kind'] in ('drop','merchant')]}))


def verify_quests():
    report=read(HERE/'equipment-paths-review.json');capture=read(HERE/'equipment-path-routes.json.gz')
    current=read(HERE/'production.json.gz');enabled={r['flag_name'] for r in current['content_flags'] if r['enabled']}
    zones={r['short_name']:r for r in current['zones']}
    sources={r['path']:r for r in report['quest_sources']['files'] if not r.get('missing')}
    old=read(OLD/'acquisition.json.gz');audit=read(OLD/'acquisition-audit.json.gz')
    recipes={r['id']:r for r in old['recipes']};entries=collections.defaultdict(list)
    for row in old['entries']:entries[row['recipe_id']].append(row)
    routes=collections.defaultdict(list)
    for row in capture['routes']:
        candidate=dict(row)
        if candidate['condition'] and any(x['zone']==row['zone'] and x['id']==row['condition'] and x['value']>=row['condition_value'] for x in capture.get('spawn_conditions',[])):
            candidate['condition']=0
        if policy.route_reason(candidate,zones,enabled) is None:routes[row['item']].append(row)
    def active(path):
        zone,filename=path.split('/');name=Path(filename).stem
        candidates=[r for r in capture['quest_spawns'] if r['zone']==zone and (r['name']==name or str(r['npc'])==name)]
        return [r for r in candidates if not r['condition'] and r['chance']>0 and all(policy.gate(r,enabled,a+'_') for a in ('s','e')) and policy.gate(zones[zone],enabled) and
                not any(f'{zone}/{r["npc"]}.{ext}' in sources and f'{zone}/{r["npc"]}.{ext}'!=path for ext in ('pl','lua'))]
    # Manually reviewed exact helper branches; item counts and faction checks stay
    # in captured source. Reachability is not a promise of faction/skill success.
    helpers={
        10117:('soltemple/Genni.pl',[10032,10000]),10118:('soltemple/Vilissia.pl',[10035,10000]),
        10119:('soltemple/Gardern.pl',[10034,10000]),10128:('soltemple/Ostorm.pl',[10031,10000]),
        19050:('lakerathe/Grud.pl',[10073]),19051:('lakerathe/Punga.pl',[10073]),19052:('lakerathe/Trug.pl',[10073]),
        17977:('soltemple/Lord_Searfire.pl',[]),12282:('kaladimb/Priestess_Ghalea.pl',[12106]),
        12298:('rathemtn/Thomas.pl',[12308]),12299:('rathemtn/Abigail.pl',[12309]),12300:('rathemtn/Marianna.pl',[12310]),
        12301:('rathemtn/David.pl',[12311]),12302:('rathemtn/Sentry_Joanna.pl',[12312]),
        12303:('rathemtn/Elisabeth.pl',[12313]),12304:('rathemtn/Nicholas.pl',[12206])}
    checks={};rchecks={}
    def recipe(rid):
        if rid in rchecks:return rchecks[rid]['passed']
        before=recipes[rid];now=table('tradeskill_recipe',before.keys(),'id='+str(rid))
        ee=entries[rid];actual=table('tradeskill_recipe_entries',ee[0].keys(),'recipe_id='+str(rid))
        passed=now==[before] and sorted(ee,key=lambda x:x['id'])==sorted(actual,key=lambda x:x['id'])
        rchecks[rid]={'passed':passed,'current':now,'entries':actual}
        return passed
    def reachable(ident):
        if ident in checks:return checks[ident]['passed']
        checks[ident]={'passed':False,'reason':'no reviewed current acquisition path'}
        if report['dependencies'].get(str(ident),{}).get('passed'):
            checks[ident]={'passed':True,'kind':'verified crafting dependency'}
        elif routes[ident]:checks[ident]={'passed':True,'kind':'current drop','routes':routes[ident]}
        elif ident in helpers:
            path,deps=helpers[ident];source=sources[path];spawns=active(path)
            grant=bool(re.search(r'(?:summonitem|SummonItem)\s*\(\s*["\']?'+str(ident)+r'\b',source['text']))
            passed=bool(grant and spawns)
            for child in deps:passed=reachable(child) and passed
            checks[ident]={'passed':passed,'kind':'reviewed quest branch','source':path,'sha256':source['sha256'],'spawns':spawns,'dependencies':deps}
        elif ident==12305:
            ee=entries[9679];passed=recipe(9679)
            for row in ee:
                if row['componentcount'] or row['iscontainer']:passed=reachable(row['item_id']) and passed
            checks[ident]={'passed':passed,'kind':'ronium recipe','recipe':9679,'dependencies':[r['item_id'] for r in ee if r['componentcount'] or r['iscontainer']]}
        else:
            prior=audit['reached'].get(str(ident),{})
            if prior.get('kind')=='recipe':
                rid=prior['recipe'];chain=audit['recipes'][str(rid)];kit=chain['container']
                passed=recipe(rid)
                for child in chain['components']:passed=reachable(child) and passed
                passed=(report['world_containers'].get(str(kit),{}).get('passed',False) if kit<1000 else reachable(kit)) and passed
                checks[ident]={'passed':passed,'kind':'reviewed recipe','recipe':rid,'dependencies':chain['components'],'container':kit}
            elif prior.get('kind')=='merchant':
                cols=old['merchants'][0].keys();rows=table('merchantlist',cols,'item='+str(ident)+' AND merchantid='+str(prior['merchant']))
                rows=[r for r in rows if policy.gate(r,enabled) and r['probability']>0 and r['min_status']==0 and r['level_required']<=50 and not r['bucket_name']]
                spawns=[r for r in capture['merchant_spawns'] if r['merchant']==prior['merchant'] and not r['condition'] and r['chance']>0 and r['zone'] in zones and policy.gate(zones[r['zone']],enabled) and all(policy.gate(r,enabled,a+'_') for a in ('s','e'))]
                checks[ident]={'passed':bool(rows and spawns),'kind':'current merchant','rows':rows,'spawns':spawns}
        return checks[ident]['passed']
    catalog=read(policy.ROOT/'docs/items/quest-armor-catalog.json')
    for family in catalog['families']:
        for path,outputs in family['scripts'].items():
            source=sources[path];lines=source['text'].splitlines();branches={}
            condition=''
            for line in lines:
                if line.lstrip().startswith(('#','--')):continue
                if any(x in line for x in ('check_handin','check_turn_in','takeItems')):condition=line
                match=re.search(r'(?:summonitem|SummonItem)\s*\(\s*["\']?(\d+)',line)
                if not match:match=re.search(r'QuestReward\(e.self,0,0,0,0,(\d+)',line)
                if match and condition:
                    ident=int(match[1])%200000
                    if ident in outputs:
                        deps=sorted({int(x) for x in re.findall(r'\b(\d+)\s*=>',condition)}|{int(x) for x in re.findall(r'item\d+\s*=\s*(\d+)',condition)})
                        branches[ident]=deps
            for ident in outputs:
                if str(ident) not in report['families']:continue
                deps=branches.get(ident);spawns=active(path);passed=deps is not None and bool(spawns)
                for child in deps or []:passed=reachable(child) and passed
                report['families'][str(ident)].update(acquisition_verified=passed,quest_source=path,quest_sha256=source['sha256'],dependencies=deps,spawns=spawns)
                report['families'][str(ident)].pop('reason',None)
    for ident in range(3150,3157):
        rid=next(r['recipe_id'] for r in old['entries'] if r['item_id']==ident and r['successcount'])
        ee=entries[rid];passed=recipe(rid);deps=[r['item_id'] for r in ee if r['componentcount']]
        for child in deps:passed=reachable(child) and passed
        passed=report['world_containers']['17']['passed'] and passed
        report['families'][str(ident)].update(acquisition_verified=passed,recipe=rid,dependencies=deps)
        report['families'][str(ident)].pop('reason',None)
    report['quest_dependencies']=checks;report['quest_recipes']=rchecks
    report['verified_families']=[int(k) for k,v in report['families'].items() if v['acquisition_verified']]
    report['held_families']=[int(k) for k,v in report['families'].items() if not v['acquisition_verified']]
    report['source_sha256']={p.relative_to(policy.ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (
        HERE/'production.json.gz',HERE/'equipment-paths.json.gz',HERE/'fixture-capture.json',HERE/'equipment-path-routes.json.gz',Path(__file__),
        OLD/'acquisition.json.gz',OLD/'acquisition-audit.json.gz',OLD/'craft-support.json.gz',OLD/'policy.json',policy.ROOT/'docs/items/quest-armor-catalog.json')}
    report['notes'].append('Current named quest bindings, exact helper branches, recipe entries and component routes reviewed. Faction, coin amounts, skill checks and owner in-game completion remain prerequisites, not simulated acceptance.')
    (HERE/'equipment-paths-review.json').write_bytes(policy.encoded(report))
    print(json.dumps({'verified':sum(r['acquisition_verified'] for r in report['families'].values()),'held_families':[k for k,v in report['families'].items() if not v['acquisition_verified']],'unverified_dependencies':[k for k,v in checks.items() if not v['passed']]}))


def main():
    identity=query("SELECT JSON_OBJECT('schema',DATABASE(),'accounts',(SELECT COUNT(*) FROM account),'characters',(SELECT COUNT(*) FROM character_data))")[0]
    assert identity==dict(schema=DATABASE,accounts=0,characters=0)
    old=read(OLD/'acquisition.json.gz'); audit=read(OLD/'acquisition-audit.json.gz')
    support=read(OLD/'craft-support.json.gz'); components=read(OLD/'components.json.gz')
    roster=read(OLD/'policy.json')['families']; current=read(HERE/'production.json.gz')
    enabled={r['flag_name'] for r in current['content_flags'] if r['enabled']}
    zones={r['short_name']:r for r in current['zones']}
    recipes={r['id']:r for r in old['recipes']}
    entries=collections.defaultdict(list)
    for r in old['entries']:entries[r['recipe_id']].append(r)
    spells={r['id']:r for r in support['spells']}
    seen={}; recipe_checks={}; object_checks={}

    def recipe(rid):
        if rid in recipe_checks:return recipe_checks[rid]['passed']
        prior=recipes[rid];now=table('tradeskill_recipe',prior.keys(),'id='+str(rid))
        ee=entries[rid];actual=table('tradeskill_recipe_entries',ee[0].keys(),'recipe_id='+str(rid))
        same=now==[prior] and sorted(actual,key=lambda x:x['id'])==sorted(ee,key=lambda x:x['id'])
        recipe_checks[rid]={'passed':same,'old_sha256':digest([prior,sorted(ee,key=lambda x:x['id'])]),
                            'current_sha256':digest([now[0] if now else None,sorted(actual,key=lambda x:x['id'])])}
        return same

    def container(kind):
        if kind in object_checks:return object_checks[kind]['passed']
        cols=['id','zoneid','version','type','min_expansion','max_expansion','content_flags','content_flags_disabled']
        now=table('object',cols,'type='+str(kind))
        valid=[r for r in now if r['version']==0 and policy.gate(r,enabled) and any(z['zoneidnumber']==r['zoneid'] and z['min_status']==0 and policy.gate(z,enabled) and z['short_name'] not in ('arena','cshome','tutoriala','tutorialb','shadowrest') for z in zones.values())]
        object_checks[kind]={'passed':bool(valid),'current':valid}
        return bool(valid)

    def merchant_spawn(merchant):
        pairs="'zone',s.zone,'npc',n.id,'condition',s._condition,'chance',e.chance"
        for a in ('s','e'):
            for f in ('min_expansion','max_expansion','content_flags','content_flags_disabled'):
                pairs+=",'"+a+'_'+f+"',"+a+'.'+f
        rows=query('SELECT DISTINCT JSON_OBJECT('+pairs+') FROM zone z JOIN spawn2 s ON s.zone=z.short_name AND s.version=z.version JOIN spawnentry e ON e.spawngroupID=s.spawngroupID JOIN npc_types n ON n.id=e.npcID WHERE z.expansion=0 AND z.version=0 AND n.merchant_id='+str(merchant))
        return [r for r in rows if not r['condition'] and r['chance']>0 and r['zone'] in zones and zones[r['zone']]['min_status']==0 and r['zone'] not in ('arena','cshome','tutoriala','tutorialb','shadowrest') and policy.gate(zones[r['zone']],enabled) and all(policy.gate(r,enabled,a+'_') for a in ('s','e'))]

    def drop(ident):
        pairs="'zone',z.short_name,'npc',n.id,'npc_name',n.name,'npc_level',n.level,'item',l.item_id,'chance',l.chance,'probability',t.probability,'lt_multiplier',t.multiplier,'ld_multiplier',l.multiplier,'spawn_chance',e.chance,'condition',s._condition,'npc_min_level',l.npc_min_level,'npc_max_level',l.npc_max_level,'trivial_min_level',l.trivial_min_level,'trivial_max_level',l.trivial_max_level"
        for a in ('s','e','lt','ld','l'):
            for f in ('min_expansion','max_expansion','content_flags','content_flags_disabled'):
                pairs+=",'"+a+'_'+f+"',"+a+'.'+f
        rows=query('SELECT DISTINCT JSON_OBJECT('+pairs+') FROM zone z JOIN spawn2 s ON s.zone=z.short_name AND s.version=z.version JOIN spawnentry e ON e.spawngroupID=s.spawngroupID JOIN npc_types n ON n.id=e.npcID JOIN loottable lt ON lt.id=n.loottable_id JOIN loottable_entries t ON t.loottable_id=lt.id JOIN lootdrop ld ON ld.id=t.lootdrop_id JOIN lootdrop_entries l ON l.lootdrop_id=ld.id WHERE z.expansion=0 AND z.version=0 AND l.item_id='+str(ident))
        return [r for r in rows if policy.route_reason(r,zones,enabled) is None]

    def reach(ident):
        if ident in seen:return seen[ident]['passed']
        r=audit['reached'].get(str(ident))
        seen[ident]={'passed':False,'prior':r}
        if not r:return False
        evidence={}; passed=False
        if r['kind']=='recipe':
            rid=r['recipe'];chain=audit['recipes'][str(rid)]
            passed=recipe(rid)
            for component in chain['components']:passed=reach(component) and passed
            kit=chain['container'];passed=(container(kit) if kit<1000 else reach(kit)) and passed
            evidence={'recipe':rid,'dependencies':chain['components'],'container':kit}
        elif r['kind']=='merchant':
            cols=list(old['merchants'][0]);rows=table('merchantlist',cols,'item='+str(ident)+' AND merchantid='+str(r['merchant']))
            valid=[x for x in rows if policy.gate(x,enabled) and x['probability']>0 and x['min_status']==0 and x['level_required']<=50 and not x['bucket_name']]
            spawns=merchant_spawn(r['merchant']);passed=bool(valid and spawns)
            evidence={'rows':valid,'spawns':spawns}
        elif r['kind']=='drop':
            routes=drop(ident);passed=bool(routes);evidence={'routes':routes}
        elif r['kind']=='spell':
            prior=spells[r['spell']]
            cols=['id','name']+[f'classes{i}' for i in range(1,17)]+[f'components{i}' for i in range(1,5)]+[f'component_counts{i}' for i in range(1,5)]+[f'effectid{i}' for i in range(1,13)]+[f'effect_base_value{i}' for i in range(1,13)]
            cols=[c for c in cols if c in prior]
            now=table('spells_new',cols,'id='+str(r['spell']))
            passed=now==[{c:prior[c] for c in cols}]
            for component in [r['scroll']]+r['components']:passed=reach(component) and passed
            evidence={'spell':r['spell'],'current':now,'dependencies':[r['scroll']]+r['components']}
        seen[ident]={'passed':passed,'prior':r,'evidence':evidence}
        return passed

    families={}
    for key,row in roster.items():
        if row['category'] in ('crafted_jewelry','crafted_armor'):
            families[key]={'category':row['category'],'acquisition_verified':reach(int(key)),'source_level':25}
        elif row['category'] in ('class_quest','ro_quest'):
            families[key]={'category':row['category'],'acquisition_verified':False,'reason':'current quest source and ingredient proof pending','source_level':25}
    report={'status':'read-only fixture acquisition review; not player acceptance','identity':identity,
            'fixture_capture_sha256':hashlib.sha256((HERE/'fixture-capture.json').read_bytes()).hexdigest(),
            'families':families,'dependencies':seen,'recipes':recipe_checks,'world_containers':object_checks,
            'notes':['Existing merchant faction/class requirements remain. Successful skill checks, travel and player acceptance are not simulated.','Only prior-reviewed dependency chains are followed; held recipes are excluded.']}
    (HERE/'equipment-paths-review.json').write_bytes(policy.encoded(report))
    print(json.dumps({'families':len(families),'verified':sum(r['acquisition_verified'] for r in families.values()),'dependencies':len(seen),'failed':[k for k,v in seen.items() if not v['passed']]}))


if __name__=='__main__':
    if '--quests-only' in sys.argv:quest_capture()
    elif '--refresh-leaves' in sys.argv:refresh_leaves()
    elif '--verify-quests' in sys.argv:verify_quests()
    else:main()
