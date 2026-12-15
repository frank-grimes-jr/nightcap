from pathlib import Path
import json
root=Path('artifacts/epics/accept/evidence')
for mode,levels in [('ally',[49,50,55,59,60]),('self',[50,59,60])]:
 for pos in range(3):
  for arm in (0,1):
   for level in levels:
    name=root/f'{mode}-{pos}-{arm}-{level}'
    trace=json.loads(name.with_suffix('.json').read_bytes())['pet_probe']
    profile=json.loads(name.with_suffix('.in').read_bytes())['builds'][0]
    a=trace['actions'][0]
    assert a['id']==10650+800000*arm and a['spell']==1939 and a['level']==level
    assert profile['classes'][pos]==14 and a['permitted']
    assert (a['target']==trace['player_entity_id'])==(mode=='self')
    assert a['started']==a['buff']==(level>=50)
    assert a['before_haste']==100 and a['after_haste']==(166 if level>=50 else 100)
    assert any(e.get('string_id')==197 for e in trace['events'])==(level<50)
print('48 boundary and recipient checks passed')
