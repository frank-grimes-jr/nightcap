"""Offline migration for the existing Court. Capture each stopped world separately."""
from copy import deepcopy
from decimal import Decimal
import json
import math
import struct
from pathlib import Path
import sys

from content_patch import patch_sql
from gilded_migration import SCOPES as OLD_SCOPES, wanted
from gilded_court import FIRST

ROOM, VERSION = 30708, 71
SCOPES = {
    **OLD_SCOPES,
    'zone': "zoneidnumber=708 OR short_name='somnium' OR id=99708",
    'instance_list': "id=30708 OR (zone=708 AND version=71)",
    'zone_points': "zone='somnium' AND version IN (-1,71)",
    'ground_spawns': "zoneid=708 AND version IN (-1,71)",
    'traps': "zone='somnium' AND version IN (-1,71)",
}
for table in ('doors', 'spawn2', 'object'):
    target = 'zoneid=708' if table == 'object' else "zone='somnium'"
    SCOPES[table] += f' OR ({target} AND version IN (-1,71))'
SCOPES['zone_state_spawns'] += ' OR (zone_id=708 AND instance_id=30708)'
KEYS = {t: ['id'] for t in SCOPES}
KEYS['spawnentry'] = ['spawngroupID', 'npcID']

# u = feet to the right of the gallery center, d = distance toward the seal.
STATIONS = [(-10.8,10),(-11,43),(-10.8,65),(-15,105),(-10.8,145),
            (10.8,145),(15,105),(10.8,65),(11,43),(10.8,10)]


def xy(u, d):
    return round(314.7+(u+d)/math.sqrt(2), 3), round(-132.8+(u-d)/math.sqrt(2), 3)


def spawn_float(value):
    # Match CAST(... AS CHAR) on spawn2 FLOAT(14,6) for exact reversal.
    return format(struct.unpack('<f',struct.pack('<f',value))[0],'.6f')


def check_before(before):
    if before['scopes'] != SCOPES or set(before['rows']) != set(SCOPES):
        raise ValueError('Capture the complete vault scopes')
    rows = before['rows']
    for table in ('instance_list','zone_points','ground_spawns','traps','object'):
        if rows[table]:
            raise ValueError('Conflicting content in '+table)
    for table, expected in wanted()['rows'].items():
        if not expected:
            continue
        actual = {tuple(int(r[k]) for k in KEYS[table]):r for r in rows[table]}
        if len(actual) != len(expected) or len(rows[table]) != len(expected):
            raise ValueError('Unexpected row count in '+table)
        for ref in expected:
            row = actual[tuple(ref[k] for k in KEYS[table])]
            for k,v in ref.items():
                if (row[k] != v if isinstance(v,str) else Decimal(str(row[k])) != Decimal(str(v))):
                    raise ValueError(f'Wrong {table} {k}')
    base, = rows['zone']
    if (base['short_name'],base['zoneidnumber'],base['version'],base['expansion'],
        base['min_status'],base['bypass_expansion_check']) != ('somnium','708','0','17','80','0'):
        raise ValueError('Public Somnium drift')
    seen = set()
    for row in rows['zone_state_spawns']:
        who = int(row['npc_id'])
        if not (FIRST <= who < FIRST+10 and who not in seen and
                int(row['spawn2_id']) == int(row['spawngroup_id']) == who and
                (row['zone_id'],row['instance_id'],row['is_corpse'],row['is_zone']) == ('22','0','0','0')):
            raise ValueError('Unexpected Court checkpoint')
        seen.add(who)


def layout(before):
    check_before(before)
    after = deepcopy(before)
    r = after['rows']
    r['zone_state_spawns'] = []
    # Keep the base status and expansion restrictions even on the versioned row.
    r['zone'].append(dict(r['zone'][0], id='99708', version=str(VERSION),
        long_name='The Gilded Court', safe_x='308.336', safe_y='-126.436', safe_z='-23.286',
        safe_heading='192', canbind='0', cancombat='0', canlevitate='0', castoutdoor='0',
        peqzone='0', shard_at_player_count='0', graveyard_id='0'))
    r['instance_list'] = [dict(id=str(ROOM),zone='708',version=str(VERSION),is_global='0',
        start_time='0',duration='0',expire_at='0',never_expires='1',notes='Nightcap Gilded Court')]
    for row in r['spawn2']:
        u,d = STATIONS[int(row['id'])-FIRST]
        x,y = xy(u,d)
        a,b = xy(0,d-(14 if d==10 else 6))
        heading = round(math.atan2(a-x,b-y)*256/math.pi)%512
        row.update(zone='somnium',version=str(VERSION),x=spawn_float(x),y=spawn_float(y),
                   z=spawn_float(-23.286),heading=spawn_float(heading))
    # Door DB IDs and client IDs are stable. Only the two emerald chests transport.
    doors = {
        0: ('somnium',*xy(0,163),448,105),
        1: ('somnium',*xy(0,52),448,100),
        2: ('ecommons',-53,-1780,0,135),
        3: ('somnium',*xy(0,-20),192,128),
        6: ('ecommons',-53,-1762,0,50),
        9: ('ecommons',-63,-1781,0,90),
        15: ('ecommons',-43,-1781,0,90),
        12: ('somnium',*xy(-12,130),448,78),
        14: ('somnium',*xy(12,130),448,78),
    }
    kept = []
    for row in r['doors']:
        key = int(row['id'])-FIRST
        if key not in doors:
            continue
        area,x,y,angle,size = doors[key]
        ec = area == 'ecommons'
        row.update(zone=area,version='0' if ec else str(VERSION),pos_x=str(x),pos_y=str(y),
                   pos_z='0' if ec else '-27.028',heading=str(angle),size=str(size))
        if key in (12,14):
            row['name'] = 'NCGFLAG'
        if key == 6:
            row['name'] = 'NCGRUG'
        kept.append(row)
    r['doors'] = kept
    return after


def generate(before, rollback=False):
    after = layout(before)
    src,dst = (after,before) if rollback else (before,after)
    # Restoring old EC checkpoints is valid only before admission. Never evict visitors.
    guard = """SELECT COUNT(*) INTO n FROM instance_list_player WHERE id=30708 FOR UPDATE;
IF n<>0 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Court membership present'; END IF;
SELECT COUNT(*) INTO n FROM character_data WHERE zone_instance=30708 FOR UPDATE;
IF n<>0 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Court occupancy present'; END IF;
SELECT COUNT(*) INTO n FROM nightcap_treasure_config WHERE id=1 AND revision=2026122601 AND sales=0 FOR UPDATE;
IF n<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Pause treasure sales first'; END IF;"""
    return patch_sql(src,dst,KEYS,SCOPES).replace('START TRANSACTION;', 'START TRANSACTION;\n'+guard,1)


if __name__ == '__main__':
    if len(sys.argv)!=3 or sys.argv[1] not in ('forward','rollback'):
        sys.exit('gilded_vault.py forward|rollback <verified stopped preimage.json> (SQL only)')
    print(generate(json.loads(Path(sys.argv[2]).read_bytes()),sys.argv[1]=='rollback'))
