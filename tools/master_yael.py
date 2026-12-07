"""Compile a guarded public-only Yael spawn restoration; never apply it."""
import argparse
import copy
import json
import math
import struct
from pathlib import Path

import content_patch
from pok_hub_migration import sql_value, predicate
from master_yael_capture import SCOPES, PROTECTED, CHECKS, SPAWN_ID, GROUP_ID

KEYS={'spawngroup':['id'],'spawnentry':['spawngroupID','npcID'],'spawn2':['id']}


def defaults(before, table):
    return {c[0]:None if c[4] in ('NULL',None) else c[4].strip("'")
            for c in before['schemas'][table]['columns']}


def plan(before, placement):
    if before['scopes']!=SCOPES or before['protected']!=PROTECTED:
        raise ValueError('Unexpected capture scopes')
    if set(before['checks'])!=set(CHECKS) or any(before['checks'].values()):
        raise ValueError('Reserved spawn has runtime state')
    if any(before['rows'][table] for table in SCOPES):
        raise ValueError('Yael or reserved identities already configured; review before compiling')
    npc=[n for n in before['rows']['npc_types'] if n['id']=='39138']
    if len(npc)!=1 or npc[0]['name']!='Master_Yael' or npc[0]['loottable_id']!='11768':
        raise ValueError('Yael identity or loot changed')
    if len(before['rows']['loottable_entries'])!=3 or len(before['rows']['lootdrop_entries'])!=6:
        raise ValueError('Review retained loot before restoration')
    if placement.get('status')!='PASS' or placement.get('zone')!='hole':
        raise ValueError('Validated native placement required')
    point=placement['position']
    if set(point)!={'x','y','z','heading'} or any(not math.isfinite(float(v)) for v in point.values()):
        raise ValueError('Invalid placement')
    if point['x']!=210 or point['y']!=733 or not -910<float(point['z'])<-860 or not 0<=float(point['heading'])<512:
        raise ValueError('Placement is outside reviewed Yael chamber')
    after=copy.deepcopy(before)
    group=dict(defaults(before,'spawngroup'),id=str(GROUP_ID),name='Nightcap_Public_Master_Yael',spawn_limit='1')
    entry=dict(defaults(before,'spawnentry'),spawngroupID=str(GROUP_ID),npcID='39138',chance='100',min_expansion='0',max_expansion='5')
    spawn=dict(defaults(before,'spawn2'),id=str(SPAWN_ID),spawngroupID=str(GROUP_ID),zone='hole',version='0',
               respawntime='259200',variance='43200',min_expansion='0',max_expansion='5',
               **{k:format(struct.unpack('f',struct.pack('f',float(v)))[0],'.6f') for k,v in point.items()})
    for table,row in [('spawngroup',group),('spawnentry',entry),('spawn2',spawn)]:
        after['rows'][table]=[row]
    return after


def protection(before):
    lines=[]
    for table,scope in PROTECTED.items():
        rows=before['rows'][table]
        lines += [f'SELECT COUNT(*) INTO n FROM `{table}` WHERE {scope} FOR UPDATE;',
                  f"IF n<>{len(rows)} THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Yael protected count drift: {table}'; END IF;"]
        for row in rows:
            # Compare using the same string representation as the capture; no
            # lossy FLOAT literal roundtrip for protected, unmodified NPC data.
            pred=' AND '.join(f'BINARY CAST(`{k}` AS CHAR) <=> BINARY {sql_value(v)}' for k,v in row.items())
            lines += [f'SELECT COUNT(*) INTO n FROM `{table}` WHERE {pred};',
                      f"IF n<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Yael protected row drift: {table}'; END IF;"]
    for name,sql in CHECKS.items():
        lines += [sql.replace('SELECT COUNT(*)','SELECT COUNT(*) INTO n')+';',
                  f"IF n<>0 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Yael runtime state requires review: {name}'; END IF;"]
    return '\n'.join(lines)


def generate(before, placement):
    after=plan(before,placement)
    guard=protection(before)
    forward=content_patch.patch_sql(before,after,KEYS,SCOPES)
    inverse=content_patch.patch_sql(after,before,KEYS,SCOPES)
    # Identical forward replay does not reset a spawn or its timer. Partial or
    # modified configurations still enter the strict preimage path and fail.
    exact=' AND '.join(f'(SELECT COUNT(*) FROM `{t}` WHERE {SCOPES[t]})=1 AND '
                       f'(SELECT COUNT(*) FROM `{t}` WHERE {predicate(after["rows"][t][0])})=1' for t in KEYS)
    forward=forward.replace('START TRANSACTION;','START TRANSACTION;\n'+guard+'\nIF NOT ('+exact+') THEN')
    forward=forward.replace('\nCOMMIT;','\nEND IF;\nCOMMIT;')
    inverse=inverse.replace('START TRANSACTION;','START TRANSACTION;\n'+guard)
    return after,forward,inverse


def write_package(before, placement, output):
    if output.exists():raise ValueError('Use a fresh output directory')
    after,forward,inverse=generate(before,placement)
    output.mkdir(parents=True)
    (output/'after.json').write_text(json.dumps(after,indent=2)+'\n',encoding='utf8',newline='\n')
    (output/'forward.sql').write_text(forward,encoding='utf8',newline='\n')
    (output/'rollback.sql').write_text(inverse,encoding='utf8',newline='\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before',type=Path,required=True)
    parser.add_argument('--placement',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    write_package(json.loads(args.before.read_bytes()),json.loads(args.placement.read_bytes()),args.output)
    print('Prepared one public Yael spawn/group/entry; no NPC, loot, item or custom-content writes.')
