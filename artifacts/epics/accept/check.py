from pathlib import Path
import json
root=Path('artifacts/epics/accept/evidence')
checks={2:(5532,1524),6:(20490,1926),7:(10652,1940),10:(10651,1932),11:(20544,1938),12:(14341,1931),13:(28034,1936),14:(10650,1939)}
for cls,(original,effect) in checks.items():
 for pos in range(3):
  for arm in range(2):
   name=root/f'click-{pos}-{cls}-{arm}'
   data=json.loads(name.with_suffix('.in').read_bytes())
   assert data['builds'][0]['classes'][pos]==cls
   x=json.loads(name.with_suffix('.json').read_bytes())['pet_probe']
   a=x['actions'][0]
   assert a['id']==original+800000*arm and a['spell']==effect and a['permitted']
   if cls==14:
    assert a['started'] and a['buff']
   elif cls==13:
    pet,=x['final']['pets']
    assert pet['spell']==1936 and pet['owner_id']==x['player_entity_id']
    assert x['final']['class_pets'][pos]['entity_id']==pet['entity_id']
   elif cls==2:
    assert 'Rez to world Fixture 1524 10000 928001' in name.with_suffix('.log').read_text()
   else:assert a['buff']
print('Verified 48 gate and outcome traces')
