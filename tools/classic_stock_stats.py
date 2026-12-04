"""Explicit authored Classic stats. No database access or model imports."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PATH=ROOT/'config/classic-stock-stats.json'
FIELDS=frozenset(('hp','mana','healamt','spelldmg','heroic_str'))


def fingerprint(values):
    return hashlib.sha256(json.dumps({k:int(v) for k,v in values.items()},sort_keys=True,separators=(',',':')).encode()).hexdigest()


def load(path=PATH):
    data=json.loads(path.read_text(encoding='utf8'))
    if data.get('schema_version')!=1:raise ValueError('Unsupported Classic stock schema')
    for key,row in data['families'].items():
        ident=int(key)
        if str(ident)!=key or not 0<ident<200000 or not isinstance(row['name'],str) or not row['name']:
            raise ValueError('Invalid stock family identity')
        if set(row['legacy_sha256'])!={'0','1','2','3'} or set(row['targets'])!={'0','1','2','3'}:
            raise ValueError('Incomplete stock quality family')
        for value in row['legacy_sha256'].values():
            if len(value)!=64 or any(c not in '0123456789abcdef' for c in value):raise ValueError('Invalid baseline fingerprint')
        for fields in row['targets'].values():
            if not set(fields)<=FIELDS:raise ValueError('Forbidden authored field')
            for value in fields.values():
                if type(value) is not int or not 0<=value<=2147483647 or value%5:
                    raise ValueError('Invalid authored stat value')
    return data


def apply(catalog, base_id, name, tier, legacy):
    if tier not in (0,1,2,3):raise ValueError('Unknown quality')
    row=catalog['families'].get(str(base_id))
    if row is None:return dict(legacy)
    if name!=row['name'] or fingerprint(legacy)!=row['legacy_sha256'][str(tier)]:
        raise ValueError('Authored stock baseline or identity drift')
    result=dict(legacy)
    for field,value in row['targets'][str(tier)].items():
        if value<legacy[field]:raise ValueError('Authored stock reduction')
        result[field]=value
    return result


def bootstrap_block(catalog, legacy_target, approved_target):
    """Final fresh-bootstrap overlay; guards all rows before any update."""
    lines=['-- BEGIN GENERATED CLASSIC STOCK STATS','-- Fresh bootstrap only; never run tier regeneration on a live database.',
           'DELIMITER //','CREATE PROCEDURE nightcap_classic_stock_stats()','BEGIN']
    updates=[]
    labels=('',' (Polished)',' (Exalted)',' (Ascended)')
    for key,row in sorted(catalog['families'].items(),key=lambda p:int(p[0])):
        base=int(key)
        for tier in range(4):
            ident=base+200000*tier
            name="CONVERT(X'"+(row['name']+labels[tier]).encode('utf8').hex()+"' USING utf8mb4)"
            legacy,approved=legacy_target(base,tier),approved_target(base,tier)
            def condition(values):return ' AND '.join('`'+k+'`='+str(v) for k,v in sorted(values.items()))
            guard=f'id={ident} AND BINARY Name=BINARY {name} AND (({condition(legacy)}) OR ({condition(approved)}))'
            lines.append(" IF (SELECT COUNT(*) FROM items WHERE "+guard+")<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Classic stock identity or numeric drift'; END IF;")
            fields=row['targets'][str(tier)]
            if fields:updates.append(' UPDATE items SET '+','.join('`'+f+'`='+str(v) for f,v in sorted(fields.items()))+f' WHERE id={ident};')
    lines+=updates+['END//','DELIMITER ;','CALL nightcap_classic_stock_stats();','DROP PROCEDURE nightcap_classic_stock_stats;','-- END GENERATED CLASSIC STOCK STATS']
    return '\n'.join(lines)
