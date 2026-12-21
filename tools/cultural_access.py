"""Compile a guarded, content-only migration against a reviewed Kunark snapshot."""
from collections import defaultdict
from pathlib import Path
import gzip
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / 'docs/items/cultural-access'
CATALOG = json.loads((DOC.parent / 'cultural-armor-catalog.json').read_bytes())
RECIPE = 'tradeskill_recipe'
ENTRY = RECIPE + '_entries'
BLOOD = 22519
TEMPER = 23542
KIT = 17806
FIRST = 31500
START = 260000
# Output, hammer, cultural metal, substitute stock, original trivial, forge(s).
# Keep each original Velious route untouched, including its return policy.
METAL = (
    (23626, 10479, 10449, 10426, 53, (32,)),
    (23639, 10479, 10449, 10482, 115, (32,)),
    (23677, 10489, 10466, 10427, 53, (17,)),
    (23679, 10489, 10467, 12073, 61, (17,)),
    (23717, 10477, 10434, 10426, 53, (34,)),
    (23754, 10477, 10434, 10482, 53, (34,)),
    (23791, 10478, 10455, 10426, 51, (31,)),
    (23816, 10478, 10455, 10482, 51, (31,)),
    (23853, 10489, 10440, 10426, 53, (39, 40)),
    (23963, 6027, 10459, 10482, 53, (38,)),
    (23964, 6027, 10459, 10457, 53, (38,)),
    (23977, 10489, 10449, 10482, 155, (33,)),
    (23978, 10489, 10449, 10463, 129, (33,)),
)
def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(value).hexdigest()


def dump(file, data):
    file.write_bytes((json.dumps(data, indent=2, ensure_ascii=False)+'\n').encode())


def definitions():
    for i,(out,hammer,ore,stock,trivial,forge) in enumerate(METAL):
        yield FIRST+i,out,trivial,forge,(ore,stock,TEMPER,BLOOD,hammer),hammer
    yield FIRST+len(METAL),KIT,162,(50,),(12019,12057,13006,22230,BLOOD),None


def records(names):
    recipes, entries = [], []
    for rid,out,trivial,forges,parts,hammer in definitions():
        name = names[out]+' (Kunark)'
        require(len(name.encode()) <= 63 and len(set(parts))==5, 'invalid recipe')
        recipes.append([rid,name,63,0,trivial,0,0,'Nightcap cultural smithing',0,0,0,1,1,-1,None,None])
        for k in parts:
            tool = int(k==hammer)
            entries.append([START+len(entries),rid,k,tool,tool,1,1-tool,0])
        entries.append([START+len(entries),rid,out,1,0,0,0,0])
        for forge in forges:
            entries.append([START+len(entries),rid,forge,0,0,0,0,1])
    return recipes, entries


def snapshot(path):
    return json.loads(gzip.decompress(Path(path).read_bytes()))


def plan(source):
    db = snapshot(source)
    items = db['items']
    cols = items['columns']
    v = {r[0]:dict(zip(cols,r)) for r in items['rows']}
    names = {k:x['Name'] for k,x in v.items()}
    recipes, entries = records(names)
    require(len(recipes)==14 and len(entries)==99,'row counts')
    new = {r[0] for r in recipes}
    require(not new.intersection(r[0] for r in db[RECIPE]['rows']), 'recipe collision')
    has = defaultdict(set)
    stations = defaultdict(set)
    success = defaultdict(set)
    for key,rid,k,ok,fail,qty,salvage,bag in db[ENTRY]['rows']:
        require(rid not in new and not START <= key < START+len(entries), 'entry collision')
        if qty: has[rid].add(k)
        if bag: stations[rid].add(k)
        if ok: success[rid].add(k)
    for rid,out,triv,forges,parts,hammer in definitions():
        require(not any(set(parts)==has[r] and stations[r].intersection(forges) for r in has),
                'ambiguous manual recipe '+str(rid))
        # The existing Cabilis forging hammer also equips in either hand.
        require(all(v[k]['minstatus']==0 and v[k]['slots']==(24576 if k==6027 else 0)
                    for k in (*parts,out)), 'material')
    require(v[KIT]['bagtype']==16 and v[KIT]['bagslots']==8 and v[KIT]['bagsize']==4,'wrong kit')
    trivial = {x[0]:x[4] for x in db[RECIPE]['rows'] if x[11]}
    min_triv = {}
    for x in CATALOG:
        k,r = x['ascended_item_id'],x['recipe_id']
        require(k in success[r] and stations[r]==set(x['container_ids']),'old recipe drift')
        min_triv[k] = min(trivial[r],min_triv.get(k,9999))
    masters = {k for k,t in min_triv.items() if t>=275}
    header = (ROOT/'server-mods/code/zone/cultural_catalog.h').read_text()
    native = set(map(int,re.findall(r'\d+',header.split('mastercrafted[] = {')[1].split('};')[0])))
    require(masters==native and len(masters)==485 and len(min_triv)==944,'native grade mismatch')
    chests = sorted(k for k in masters if v[k]['slots']==131072)
    require(len(chests)==41 and {623887,624367,624406,624419}<=set(chests),'chest count')
    for k in chests:
        require([v[k][f'augslot{i}type'] for i in range(1,7)]==[7,21,0,0,0,0] and
                [v[k][f'augslot{i}visible'] for i in (1,2,3)]==[1,1,1] and
                not v[k]['augslot3unk2'] and v[k]['itemtype']==10 and not v[k]['itemclass']
                and names[k].endswith(' (Ascended)'), 'chest preimage')
    for col in cols+db[RECIPE]['columns']+db[ENTRY]['columns']:
        require(re.fullmatch('[A-Za-z0-9_]+',col),'column')
    return dict(chests={str(k):items['hash'][str(k)] for k in chests},
                names={str(k):names[k] for k in sorted({v[1] for v in definitions()})},
                columns={k:y['columns'] for k,y in db.items()},
                recipes=recipes,entries=entries)


def lit(v):
    if v is None: return 'NULL'
    if isinstance(v,int): return str(v)
    require(isinstance(v,str) and '\\' not in v, 'string literal')
    return "'"+v.replace("'","''")+"'"


def values(rows):
    return ',\n'.join('('+','.join(map(lit,row))+')' for row in rows)


def migration(p, reverse=False):
    # All DDL creates temporary tables only. A failed guard rolls back all three targets.
    temp, checks, changes = [], [], []
    def guard(expr, reason):
        return "IF ("+expr+") THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Cultural access "+reason+"'; END IF;"
    for table,alias,rows,scope in [
            (RECIPE,'nc_recipe',p['recipes'],'id BETWEEN 31500 AND 31513'),
            (ENTRY,'nc_entry',p['entries'],'(id BETWEEN 260000 AND 260098 OR recipe_id BETWEEN 31500 AND 31513)')]:
        fields = p['columns'][table]
        cols = ','.join(''+chr(96)+f+chr(96) for f in fields)
        same = ' AND '.join(f'BINARY t.{chr(96)}{f}{chr(96)} <=> BINARY s.{chr(96)}{f}{chr(96)}' for f in fields)
        temp += [f'CREATE TEMPORARY TABLE {alias} LIKE {table};',
                 f'INSERT INTO {alias} ({cols}) VALUES '+values(rows)+';']
        count = f'(SELECT COUNT(*) FROM {table} WHERE {scope})'
        empty = guard(count+' <> 0',alias+' occupied')
        full = guard(count+f' <> {len(rows)} OR (SELECT COUNT(*) FROM {table} t JOIN {alias} s ON t.id=s.id WHERE {same}) <> {len(rows)}',alias+' drift')
        checks.append((full,empty) if reverse else (empty,full))
        changes.append(f'DELETE t FROM {table} t JOIN {alias} s ON s.id=t.id;' if reverse
                       else f'INSERT INTO {table} ({cols}) SELECT {cols} FROM {alias};')
    temp += ['CREATE TEMPORARY TABLE nc_chest(id INT PRIMARY KEY, digest CHAR(64));',
             'INSERT INTO nc_chest VALUES '+values([(int(k),h) for k,h in p['chests'].items()])+';']
    cols = ','.join('0' if f=='augslot3type' else f'i.{chr(96)}{f}{chr(96)}' for f in p['columns']['items'])
    def item(t):
        return guard(f'(SELECT COUNT(*) FROM items i JOIN nc_chest s ON i.id=s.id WHERE i.augslot3type={t} AND SHA2(JSON_ARRAY({cols}),256)=s.digest) <> 41','chest drift')
    checks.append((item(22),item(0)) if reverse else (item(0),item(22)))
    if reverse: changes.reverse()
    changes.append('UPDATE items i JOIN nc_chest s ON i.id=s.id SET i.augslot3type='+('0' if reverse else '22')+';')
    tables="('items','tradeskill_recipe','tradeskill_recipe_entries')"
    return '\n'.join(['-- MariaDB 10.11. Run only under a stopped game before reopening.',
        *temp,'DELIMITER //','BEGIN NOT ATOMIC',
        'DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;',
        'START TRANSACTION;',
        guard(f"(SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE() AND table_name IN {tables} AND engine='InnoDB') <> 3",'requires InnoDB'),
        guard(f"EXISTS (SELECT 1 FROM information_schema.triggers WHERE trigger_schema=DATABASE() AND event_object_table IN {tables})",'trigger'),
        *[c[0] for c in checks],*changes,*[c[1] for c in checks],
        'COMMIT;','END//','DELIMITER ;','DROP TEMPORARY TABLE nc_recipe,nc_entry,nc_chest;',''])


if __name__=='__main__':
    info=plan(sys.argv[1])
    dump(DOC/'plan.json',info)
    for op in ('forward','rollback'):
        (DOC/(op+'.sql')).write_bytes(migration(info,op=='rollback').encode())
    print(len(info['recipes']),len(info['entries']),len(info['chests']))
