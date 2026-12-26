"""Generate additive Gilded Court SQL, or a rollback from an authenticated install snapshot."""
from decimal import Decimal
import json
import sys

from gilded_court import CENTER, FIRST, DOOR, DECOR, PEOPLE, roster
from content_patch import patch_sql

LAST = FIRST + len(PEOPLE) - 1
NPC = f'BETWEEN {FIRST} AND {LAST}'
NAMES = ','.join("'"+person[0]+"'" for person in PEOPLE)
SCOPES = {
    'npc_types': f'id {NPC} OR name IN ({NAMES})',
    'spawngroup': f"id {NPC} OR name LIKE 'NCGildedCourt%'",
    'spawnentry': f'spawngroupID {NPC} OR npcID {NPC}',
    'spawn2': f"id {NPC} OR spawngroupID {NPC} OR (zone='ecommons' AND x BETWEEN -102 AND -5 AND y BETWEEN -1867 AND -1766)",
    'doors': f"id BETWEEN {FIRST} AND {FIRST+len(DECOR)-1} OR (zone='ecommons' AND (doorid BETWEEN {DOOR} AND {DOOR+len(DECOR)-1} OR (pos_x BETWEEN -102 AND -5 AND pos_y BETWEEN -1867 AND -1766)))",
    'object': "zoneid=22 AND xpos BETWEEN -102 AND -5 AND ypos BETWEEN -1867 AND -1766",
    'zone_state_spawns': f'npc_id {NPC} OR spawn2_id {NPC} OR spawngroup_id {NPC}',
}
KEYS = {t:['id'] for t in SCOPES}
KEYS['spawnentry'] = ['spawngroupID','npcID']


def empty():
    return {'rows': {table: [] for table in KEYS}}


def wanted():
    result = empty()
    rows = result['rows']
    for p in roster():
        i = p['id']
        red,green,blue = p['rgb']
        rows['npc_types'].append({
            'id':i, 'name':p['name'], 'lastname':p['lastname'], 'level':50, 'maxlevel':50,
            'class':1, 'race':p['race'], 'gender':p['gender'], 'bodytype':1, 'hp':100000,
            'size':p['size'], 'texture':p['texture'], 'armortint_red':red, 'armortint_green':green,
            'armortint_blue':blue, 'armortint_id':0, 'merchant_id':0, 'loottable_id':0,
            'npc_faction_id':0, 'npc_spells_id':0, 'skip_global_loot':1, 'isquest':1,
            'unique_spawn_by_name':1, 'findable':1, 'spawn_limit':1, 'show_name':1,
            'special_abilities':'19,1^20,1^24,1^35,1', 'keeps_sold_items':0})
        rows['spawngroup'].append(dict(id=i,name=f'NCGildedCourt{i}',spawn_limit=1))
        rows['spawnentry'].append(dict(spawngroupID=i,npcID=i,chance=100))
        rows['spawn2'].append(dict(id=i,spawngroupID=i,zone='ecommons',version=0,
                                   x=p['x'],y=p['y'],z=3.75,heading=p['heading'],
                                   respawntime=60,variance=0,pathgrid=0,animation=0,min_expansion=0,max_expansion=-1))
    for j,(name,x,y) in enumerate(DECOR):
        rows['doors'].append(dict(id=FIRST+j,doorid=DOOR+j,zone='ecommons',version=0,
                                  name=name,pos_x=CENTER[0]+x,pos_y=CENTER[1]+y,pos_z=0,
                                  heading=0,size=100,opentype=58,dest_zone='NONE',dest_instance=0,
                                  triggerdoor=0,triggertype=0,door_param=0,dz_switch_id=0,is_ldon_door=0,
                                  keyitem=0,lockpick=0,guild=0,client_version_mask=4294967295))
    return result


def generate(receipt=None):
    if receipt is None:
        return patch_sql(empty(),wanted(),KEYS,SCOPES)
    # Require the private complete post-install capture, never an ad hoc partial match.
    if receipt['scopes'] != SCOPES:
        raise ValueError('Wrong release scope')
    for table, expected in wanted()['rows'].items():
        import re
        columns = set(re.findall(r'^\s*\x60([a-zA-Z_0-9]+)\x60 ',receipt['schemas'][table]['create'],re.M))
        key = KEYS[table][0]
        actual = receipt['rows'][table]
        lookup = {int(row[key]):row for row in actual}
        if len(lookup)!=len(expected) or len(actual)!=len(expected):
            raise ValueError('Unexpected receipt rows: '+table)
        for row in expected:
            found = lookup[int(row[key])]
            if set(found) != columns:
                raise ValueError('Partial receipt: '+table)
            for field,value in row.items():
                other = found[field]
                if isinstance(value,(int,float)):
                    if Decimal(str(other))==Decimal(str(value)):
                        continue
                if other!=value:
                    raise ValueError(f'Unexpected receipt: {table}.{field}')
    sql = patch_sql(receipt,empty(),dict(reversed(list(KEYS.items()))),SCOPES)
    # Tessa is a recovery point even after new sales are paused.
    marker = 'START TRANSACTION;'
    if sql.count(marker) != 1:
        raise ValueError('Missing court rollback transaction')
    return sql.replace(marker, marker+"""
SELECT COUNT(*) INTO n FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE()
 AND TABLE_NAME IN ('nightcap_treasure_config','nightcap_treasure_maps');
IF n=1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Incomplete treasure installation'; END IF;
IF n=2 THEN
 SELECT COUNT(*) INTO n FROM nightcap_treasure_config WHERE id=1 AND sales=0 AND revision=2026122601 FOR UPDATE;
 IF n<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Close treasure sales first'; END IF;
 SELECT COUNT(*) INTO n FROM nightcap_treasure_maps WHERE claimed_at IS NULL FOR UPDATE;
 IF n<>0 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Outstanding treasure maps'; END IF;
END IF;""")


if __name__=='__main__':
    if sys.argv[1:] == ['preview']:
        print(generate())
    elif len(sys.argv)==3 and sys.argv[1]=='rollback':
        with open(sys.argv[2], encoding='utf8') as f:
            print(generate(json.load(f)))
    else:
        sys.exit('Use preview or rollback <verified post-install capture>. Outputs SQL only.')
