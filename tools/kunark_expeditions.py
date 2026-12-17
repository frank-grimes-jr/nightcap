"""Compile the reviewed Kunark additions. Install only with the paired zone."""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]
DUNGEONS=json.loads((ROOT/'config/kunark-expeditions.json').read_bytes())
POINTS=json.loads((ROOT/'config/kunark-waypoints.json').read_bytes())
KEEPERS={d['zone']:d['keeper'] for d in DUNGEONS}
IDS=','.join(str(w['id']) for w in POINTS)
FILTERS={
    'npc_types':'id BETWEEN 997950 AND 997959',
    'spawngroup':'id BETWEEN 997950 AND 997959',
    'spawnentry':'spawngroupID BETWEEN 997950 AND 997959',
    'spawn2':'id BETWEEN 9940000 AND 9940041',
    'tasks':'id BETWEEN 9746 AND 9765',
    'task_activities':'taskid BETWEEN 9746 AND 9765',
    'titles':'id=995502 OR title_set=101',
    'nightcap_waypoints':f'zone_id IN ({IDS})',
}
COUNTS=[10,10,10,42,20,86,1,26]


def quote(value):
    return "'"+value.replace("'","''")+"'"


def compile_sql(columns):
    assert len(POINTS)==26 and len(set(KEEPERS))==10 and 108 not in KEEPERS
    assert sum(len(d['bosses']) for d in DUNGEONS)==33
    result=[]
    def insert(table, fields, values):
        result.append(f'INSERT INTO {table} ({fields}) VALUES ({values});')
    def clone(table, key, original, edits):
        cols=columns[table]
        assert set(edits)<=set(cols)
        keys=','.join('' + chr(96)+k+chr(96) for k in cols)
        vals=','.join(str(edits.get(k,chr(96)+k+chr(96))) for k in cols)
        result.append(f'INSERT INTO {table} ({keys}) SELECT {vals} FROM {table} WHERE {key}={original};')
    for index,d in enumerate(DUNGEONS):
        keeper=d['keeper']
        clone('npc_types','id',999233,dict(id=keeper,lastname=quote(d['short'])))
        insert('spawngroup','id,name,spawn_limit',f"{keeper},'KunarkKeeper_{d['short']}',0")
        insert('spawnentry','spawngroupID,npcID,chance,min_expansion',f'{keeper},{keeper},100,1')
        for raid in (0,1):
            task=9746+index*2+raid
            title=d['name']+(' - Raid' if raid else ' - Grind')
            clone('tasks','id',9744+raid,dict(id=task,title=quote(title),description=quote('Earn personal credit for each listed objective.')))
            for j,enc in enumerate(d['bosses']+[None]):
                name=enc['name'] if enc else 'Dungeon Journal'
                desc='Defeat '+name if enc else 'Full dungeon clear: earn all boss credits.'
                clone('task_activities','taskid',f"9744 AND activityid={0 if enc else 4}",
                      dict(taskid=task,activityid=j,target_name=quote(name),description_override=quote(desc),zones=d['zone']))
    clone('titles','id',398,dict(id=995502,suffix=quote('the Kunark Pathfinder'),title_set=101))
    sid=9940000
    for w in POINTS:
        z=w['id']
        assert bool(w['keepers'])==(z in KEEPERS)
        x,y,h=w['crystal']
        insert('nightcap_waypoints','zone,zone_id,x,y,z,heading,is_dungeon',f"'{w['zone']}',{z},{x},{y},{h},0,{int(z in KEEPERS or z==108)}")
        for group,places in [(999240,[w['crystal']]+w['secondary']),(KEEPERS.get(z),w['keepers'])]:
            for x,y,h in places:
                insert('spawn2','id,spawngroupID,zone,version,x,y,z,heading,respawntime,min_expansion',
                       f"{sid},{group},'{w['zone']}',0,{x},{y},{h},0,60,1")
                sid+=1
    assert sid==9940042
    return '\n'.join(result)


def undo_sql():
    return '\n'.join(f'DELETE FROM {table} WHERE {where};' for table,where in reversed(list(FILTERS.items())))
