"""Plan only the reviewed Ascended armor outputs. Does not connect to a database."""
import argparse
from collections import defaultdict, Counter
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'docs/items/cultural-armor-catalog.json'
COLUMNS = 'ac hp mana astr awis aint heroic_str heroic_wis heroic_int mr healamt spelldmg'.split()
# Trivial floor, HP, mana, AC gain, attribute, heroic, HA/SD primary, secondary
BANDS = [(0, 20, 15, 3, 6, 1, 5, 5),
         (150, 35, 25, 5, 10, 2, 10, 5),
         (200, 60, 50, 10, 15, 5, 15, 10),
         (250, 75, 60, 11, 17, 5, 15, 10),
         (275, 90, 80, 4, 20, 6, 20, 10),
         (325, 100, 85, 6, 22, 7, 20, 15)]
# Pair weights keep wrists modest. Keep jewelry-sized slots below the torso.
WEIGHT = {4:100,8:65,32:75,64:85,128:90,256:85,1536:55,4096:85,
          131072:130,262144:115,524288:85,1048576:100}
MASKS = {1 << n for n in range(1,17) if n != 13}
sha = lambda b: hashlib.sha256(b).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def grade(item, trivial):
    if trivial >= 275:
        return 'mastercrafted'
    # These twelve Imbued Cabilis pieces have no deity restriction.
    if item['deity'] or 621191 <= item['id'] <= 621202:
        return 'imbued'
    return 'basic'


def stats(item, trivial, quality=None):
    # Floors are computed once from reviewed inputs, never from an upgraded copy.
    tier,hp,mana,ac,stat,heroic,primary,secondary = max(r for r in BANDS if r[0] <= trivial)
    if quality == 'basic' and tier >= 200:
        hp,mana,ac,stat,heroic,primary,secondary = (35 if tier==200 else 40),25,5,10,2,10,5
    if quality == 'imbued' and tier < 200:
        hp,mana,ac,stat,heroic,primary,secondary = (45 if tier==0 else 50),40,7,12,3,10,5
    weight = WEIGHT[item['slots']]
    def pool(value):
        return (value * weight + 250) // 500 * 5
    def scale(value):
        return (value * weight + 50) // 100
    old = {c:item[c] for c in COLUMNS}
    new = old.copy()
    def floor(c, value):
        new[c] = max(old[c], value)
    floor('hp',pool(hp))
    # Keep robes and light armor lighter than equivalent plate.
    gain = min(scale(ac), max(1, (old['ac'] * 3 + 4) // 5))
    floor('ac',old['ac'] + gain)
    wis = old['awis'] > 0 or old['heroic_wis'] > 0
    intel = old['aint'] > 0 or old['heroic_int'] > 0
    melee = old['astr'] > 0 or old['heroic_str'] > 0
    if wis or intel or old['mana'] > 0:
        floor('mana',pool(mana))
    for key,active in [('str',melee),('wis',wis),('int',intel)]:
        if active:
            floor('a'+key,scale(stat))
            floor('heroic_'+key,scale(heroic))
    if wis or intel:
        floor('healamt',pool(primary if wis else secondary))
        floor('spelldmg',pool(primary if intel else secondary))
    if old['mr'] > 0:
        floor('mr',scale(min(15,stat)))
    return tier,old,new


def plan(snapshot):
    catalog = json.loads(CATALOG.read_bytes())
    recipes = {row['id']:row for row in snapshot['recipe']}
    entries = {row['id']:row for row in snapshot['entry']}
    items = {row['id']:row for row in snapshot['item']}
    require(len(items)==len(snapshot['item'])==1888 and len(recipes)==len(catalog)==1041
            and len(entries)==len(snapshot['entry'])==8820, 'capture size')
    costs = defaultdict(list)
    for r in catalog:
        i = r['ascended_item_id']
        recipe = recipes[r['recipe_id']]
        e = entries[r['entry_id']]
        require(recipe['enabled']==1 and recipe['tradeskill'] in (61,63) and
                e['recipe_id']==r['recipe_id'] and e['item_id']==i and e['successcount']==1
                and not any(e[c] for c in ('componentcount','failcount','salvagecount','iscontainer')), 'recipe drift')
        base, item = items[r['base_item_id']], items[i]
        require(i==base['id']+600000 and item['Name']==r['name']+' (Ascended)'
                and item['deity'] in MASKS | {0} and item['slots'] in WEIGHT
                and all(item[k]==base[k] for k in ('classes','deity','slots','races','itemtype'))
                and item['itemtype']==10 and item['classes'] & 65535, 'identity drift')
        costs[i].append(recipe['trivial'])
    rows=[]
    for i in sorted(costs):
        item=items[i]
        trivial=min(costs[i])
        quality=grade(item,trivial)
        band,old,new=stats(item,trivial,quality)
        require(all(type(v) is int and old[c]<=v<= (32767 if c in ('hp','mana','ac') else 127)
                    for c,v in new.items()) and new!=old, f'stat range {i}')
        require(re.fullmatch('[a-f0-9]{64}',item['before_hash']), 'hash')
        rows.append(dict(id=i, mask=item['deity'], slots=item['slots'], trivial=trivial, band=band, grade=quality,
                         before=old, after=new, digest=item['before_hash']))
    require(len(rows)==944 and sum(bool(x['mask']) for x in rows)==615, 'scope')
    require(Counter(r['grade'] for r in rows)==dict(basic=223, imbued=236, mastercrafted=485),'tier drift')
    return rows


def header(rows):
    lines=['#pragma once', '// Generated by tools/cultural_sets.py. Worn Ascended items with a single deity.',
           'namespace CulturalArmor {','struct Piece { unsigned id, mask, slots; };',
           'static constexpr Piece pieces[] = {']
    for row in rows:
        if row['mask']:
            lines.append('\t{%d, %d, %d},' % (row['id'],row['mask'],row['slots']))
    masters=[str(r['id']) for r in rows if r['grade']=='mastercrafted']
    lines.extend(['};','static constexpr unsigned mastercrafted[] = {'])
    for i in range(0,len(masters),10):
        lines.append('\t'+', '.join(masters[i:i+10])+',')
    return '\n'.join(lines+['};','}'])+'\n'


def sql(snapshot, rows, reverse=False):
    # Compare a full-row fingerprint with modified fields projected back to
    # their original values, and check every projected field independently.
    columns=snapshot['columns']['item']
    require(len(set(columns))==len(columns) and set(COLUMNS)<=set(columns) and
            all(re.fullmatch('[a-zA-Z_][a-zA-Z0-9_]*',c) for c in columns), 'schema')
    before,after=('n','o') if reverse else ('o','n')
    schema=','.join(f'{p}_{c} INT NOT NULL' for p in 'on' for c in COLUMNS)
    values=[]
    for r in rows:
        values.append("(%d,'%s',%s)" % (r['id'],r['digest'],','.join(
            str(r[side][c]) for side in ('before','after') for c in COLUMNS)))
    compare=','.join('p.o_'+c if c in COLUMNS else f'i.`{c}`' for c in columns)
    def guard(prefix):
        check=' AND '.join(f'i.`{c}`=p.{prefix}_{c}' for c in COLUMNS)
        return f"""IF (SELECT COUNT(*) FROM items i JOIN nc_culture_plan p ON i.id=p.id
  WHERE {check} AND SHA2(JSON_ARRAY({compare}),256)=p.fingerprint) <> 944
  THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Cultural armor row drift'; END IF;"""
    updates=', '.join(f'i.`{c}`=p.{after}_{c}' for c in COLUMNS)
    setup='\n'.join('INSERT INTO nc_culture_plan VALUES '+','.join(values[n:n+100])+';'
                     for n in range(0,len(rows),100))
    return f"""CREATE TEMPORARY TABLE nc_culture_plan (id INT PRIMARY KEY, fingerprint CHAR(64), {schema}) ENGINE=InnoDB;
{setup}
DELIMITER //
CREATE PROCEDURE nc_culture_stats()
BEGIN
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
 START TRANSACTION;
 IF (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='items')<>{len(columns)}
 OR (SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE() AND table_name='items' AND engine='InnoDB')<>1
 OR EXISTS (SELECT 1 FROM information_schema.triggers WHERE trigger_schema=DATABASE() AND event_object_table='items')
 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Cultural armor schema drift'; END IF;
 {guard(before)}
 UPDATE items i JOIN nc_culture_plan p ON i.id=p.id SET {updates};
 IF ROW_COUNT()<>944 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Cultural armor count mismatch'; END IF;
 {guard(after)}
 COMMIT;
END//
DELIMITER ;
CALL nc_culture_stats();
DROP PROCEDURE nc_culture_stats;
DROP TEMPORARY TABLE nc_culture_plan;
"""


def generate(path, output):
    data=json.loads(path.read_bytes())
    rows=plan(data)
    output.mkdir(parents=True,exist_ok=True)
    files={'forward.sql':sql(data,rows), 'rollback.sql':sql(data,rows,True),
           'cultural_catalog.h':header(rows),'stats.json':json.dumps(rows,separators=(',',':'))+'\n'}
    for name,text in files.items():
        (output/name).write_bytes(text.encode())
    return dict(sha256={k:sha(v.encode()) for k,v in files.items()}, snapshot=sha(path.read_bytes()),
                counts=Counter(r['band'] for r in rows), grades=Counter(r['grade'] for r in rows),
                masks=Counter(r['mask'] for r in rows),
                example=next(r for r in rows if r['id']==623414))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('snapshot',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    print(json.dumps(generate(args.snapshot,args.output),indent=2))
