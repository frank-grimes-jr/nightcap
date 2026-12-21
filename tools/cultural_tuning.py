"""Offline tuning from a Kunark capture. Never derive a missing match from another family."""
import json
import sys
import re
from collections import Counter, defaultdict
from statistics import median
from cultural_access import ROOT, CATALOG, snapshot, require, dump, digest, values

DOC = ROOT/'docs/items/cultural-tuning'
FIELDS = ('ac','hp','mana','mr')
TARGET = {'Basic':'Ordinary','Imbued':'Elite','Mastercrafted':'Raid'}
ROBES = {624282,624294,624306}
RAIDS = {86014,91093,94009,96089,102112,105153,103055,103056,103080}
BOSSES = {108509,108510,108511,108512,108513,108517}
DUNGEONS = set('charasis chardok citymist dalnir droga kaesora karnor kurn nurga sebilis'.split())
NONCASTER = {'WAR','MNK','ROG','BER'}


ACTIVE = {row[0]:row for row in json.loads((DOC/'active.json').read_bytes())}


def load():
    return json.loads((DOC/'comparisons.json').read_bytes())


def qualify(p):
    """Class armor belongs to high-end dungeons even on a lower-level host."""
    if not (p['expansion']==1 and p['chance']>0 and 0<p['quality']<=1 and
            p['spawn'] and p['pool'] and p['table'] and p['base']+600000==p['id']
            and p['minimum']<=60 and (not p['maximum'] or p['maximum']>=60)):
        return False
    path=[p[t] for t in ('id','base','npc','zone','level','table','pool')]
    path.append([p['spawn']] if p['spawn']!='trigger' else [])
    path.extend(p[t] for t in ('chance','quality','minimum','maximum'))
    if ACTIVE.get(p['id'])!=path:
        return False
    npc,zone,lv=p['npc'],p['zone'],p['level']
    if npc in BOSSES:
        kind='Peak' if zone=='veeshan' else ''
    elif npc==89154:
        kind='Trakanon' if zone=='sebilis' else ''
    elif npc in RAIDS:
        kind='Raid'
    elif not p['raid'] and zone in DUNGEONS and 30<=lv<=60:
        kind='Elite' if lv>50 or p['sustain'] else 'Ordinary'
    else:
        return False
    return kind==p['target']


def match(x,p,creation):
    if (x['armor']=='Unclear' or x['armor']!=p['armor'] or x['slots']!=p['slots']
            or x['id']==p['id'] or not qualify(p)):
        return {}
    for v in (x,p):
        if (v['minstatus'] or v['itemtype']!=10 or max(v['reqlevel'],v['reclevel'])>60
                or not 600000<v['id']<800000 or not v['name'].endswith(' (Ascended)')):
            return {}
    if p['target'] in ('Peak','Trakanon'):
        if x['grade']!='Mastercrafted' or x['slots']!=131072 or x['sockets']!=[7,21,22]:
            return {}
    elif TARGET[x['grade']]!=p['target']:
        return {}
    races=x['races']&p['races']
    classes=x['classes']&p['classes']
    if not races or not classes:
        return {}
    legal={}
    for race,job,faith in creation:
        if (races&(1<<race) and classes&(1<<job) and
                x['deity'] in (0,faith) and p['deity'] in (0,faith)):
            legal.setdefault(job,(race,faith))
    return legal


def comparisons(data):
    require(data['era']==1 and data['character_select']==522239,'era')
    require(len(data['items'])==len({x['id'] for x in data['items']})==944,'coverage')
    require(len(data['peers'])==len({x['id'] for x in data['peers']}) and
            all(qualify(p) for p in data['peers']),'invalid peer source')
    for x in data['items']:
        cases=defaultdict(list)
        for p in data['peers']:
            for job,(race,faith) in match(x,p,data['creation']).items():
                cases[p['target'],data['classes'][job]].append((p,data['races'][race],faith))
        yield x,cases


def round5(n):
    return int((n+2.5)//5)*5


def tune(x,cases):
    """Reserve room for faith bonuses, raid materials, focus and sustain."""
    tier=x['grade']
    out={f:x[f] for f in FIELDS}
    rows={p['id']:p for (target,job),pairs in cases.items()
          if target==TARGET[tier] for p,_,_ in pairs}
    if not rows:
        return out
    # One vote per distinct drop. Prefer specialist class sets when they exist.
    peers=list(rows.values())
    dedicated=[p for p in peers if p['sustain'] and p['classes'].bit_count()==1]
    chosen=dedicated or peers
    def mid(field):
        return median(p[field] for p in chosen)
    def floor(key,value):
        out[key]=max(out[key],int(value))
    hp,ac=mid('hp'),mid('ac')
    casters={p['id'] for (target,job),pairs in cases.items() if job not in NONCASTER
             and target==TARGET[tier] for p,_,_ in pairs}
    pools=[p['mana'] for p in chosen if p['id'] in casters and p['mana']>0]
    mana=median(pools) if pools else 0
    if tier=='Basic':
        # A small ordinary deficit never grants the whole rare drop's budget.
        floor('ac',min(x['ac']+5,round(.92*ac)))
        floor('hp',min(x['hp']+15,round5(.85*hp)))
        if x['mana']:
            floor('mana',min(x['mana']+10,round5(.80*mana)))
    elif tier=='Imbued':
        floor('ac',min(x['ac']+7,round(.93*ac)))
        floor('hp',min(90,round5(.78*hp)))
        if x['mana']:
            floor('mana',min(85,round5(.78*mana)))
    else:
        # Redistribute excess AC only with a substantial matching HP deficit.
        floor('ac',min(x['ac']+10,round(.93*ac)))
        floor('hp',min(155,round5(.82*hp)))
        if x['mana']:
            floor('mana',min(130,round5(.82*mana)))
        if hp>=140 and x['ac']>1.2*ac and out['hp']>=x['hp']+10:
            out['ac']=max(round(.80*x['ac']),round(1.12*ac))
    # One modest magic resist line. No blanket five-resist grant.
    if mid('resists')>=15 and x['resists']<mid('resists')*.5:
        cap={'Basic':3,'Imbued':7,'Mastercrafted':10}[tier]
        floor('mr',min(cap,round(mid('resists')*.30)))
    return out


def plan(path):
    db=snapshot(path)
    t=db['items']
    cols=t['columns']
    live={r[0]:dict(zip(cols,r)) for r in t['rows']}
    require(all(re.fullmatch('[A-Za-z0-9_]+',c) for c in cols),'column')
    catalog=defaultdict(set)
    for v in CATALOG:
        catalog[v['ascended_item_id']].add(v['recipe_id'])
    changes={}
    data=load()
    require({x['id'] for x in data['items']}==set(catalog),'catalog')
    for x,cases in comparisons(data):
        k=x['id']
        old={f:x[f] for f in FIELDS}
        require(set(x['recipes'])==catalog[k] and live[k]['Name']==x['name'] and
                all(live[k][f]==x[f] for f in (*FIELDS,'classes','races','deity','material','slots')),'capture mismatch')
        new=tune(x,cases)
        if new!=old:
            require(any(target==TARGET[x['grade']] for target,_ in cases),'absent peer')
            changes[str(k)]=dict(before=old,after=new,sha=t['hash'][str(k)])
    return dict(changes=changes,columns={k:v['columns'] for k,v in db.items()})


def migration(p,reverse=False):
    a,b=('new','old') if reverse else ('old','new')
    tick=chr(96)
    fields=','.join(f'{prefix}_{f} INT NOT NULL' for prefix in ['old','new'] for f in FIELDS)
    rows=[(int(k),entry['sha'],*(entry[t][f] for t in ['before','after'] for f in FIELDS))
          for k,entry in p['changes'].items()]
    cols=','.join('s.old_'+f if f in FIELDS else f'i.{tick}{f}{tick}' for f in p['columns']['items'])
    def guard(expr,message):
        return f"IF ({expr}) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Cultural tuning {message}'; END IF;"
    def check(prefix):
        eq=' AND '.join(f'i.{f}=s.{prefix}_{f}' for f in FIELDS)
        return guard(f'(SELECT COUNT(*) FROM items i JOIN nc_tune s ON i.id=s.id WHERE {eq} AND SHA2(JSON_ARRAY({cols}),256)=s.digest) <> {len(rows)}','row mismatch')
    edits=','.join(f'i.{f}=s.{b}_{f}' for f in FIELDS)
    return '\n'.join(['-- MariaDB 10.11. Stopped game, before admissions only.',
        f'CREATE TEMPORARY TABLE nc_tune(id INT PRIMARY KEY,digest CHAR(64),{fields});',
        'INSERT INTO nc_tune VALUES '+values(rows)+';',
        'DELIMITER //','BEGIN NOT ATOMIC',
        'DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;',
        'START TRANSACTION;',
        guard("(SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE() AND table_name='items' AND engine='InnoDB') <> 1",'engine'),
        guard("EXISTS (SELECT 1 FROM information_schema.triggers WHERE trigger_schema=DATABASE() AND event_object_table='items')",'trigger'),
        'SELECT COUNT(*) INTO @nc_locked FROM items i JOIN nc_tune s ON i.id=s.id FOR UPDATE;',
        guard(f'@nc_locked <> {len(rows)}','missing row'),
        check(a),'UPDATE items i JOIN nc_tune s ON i.id=s.id SET '+edits+';',
        guard(f'ROW_COUNT() <> {len(rows)}','write count'),check(b),
        'COMMIT;','END//','DELIMITER ;','DROP TEMPORARY TABLE nc_tune;',''])


if __name__=='__main__':
    result=plan(sys.argv[1])
    dump(DOC/'plan.json',result)
    for op in ('forward','rollback'):
        (DOC/(op+'.sql')).write_bytes(migration(result,op=='rollback').encode())
    print('tuned',len(result['changes']))
