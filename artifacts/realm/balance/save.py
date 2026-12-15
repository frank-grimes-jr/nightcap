from setup import *
import csv,collections,statistics
out=go('python3','final.py')
assert out.startswith(b'600')
print(out.decode()[:515])
(a/'results.csv').write_bytes(go('cat','results.csv'))
rows=list(csv.DictReader(open(a/'results.csv')))
for key in ['baseline','active','half']:
 for boss in sorted(set(r['boss'] for r in rows)):
  v=[r for r in rows if r['series']==key and r['mode']=='600' and r['heal']=='9' and r['boss']==boss]
  if v:print(key,boss,[r['result'][:3] for r in v],statistics.median(float(r['remaining_pct']) for r in v))
for boss in ['Venril Sathir','Trakanon']:
 print(boss,collections.Counter((r['profile'],r['gear'],r['result']) for r in rows if r['boss']==boss and r['mode'] in ['180','1658']))
print('kills',collections.Counter((r['series'],r['boss']) for r in rows if r['result'] not in ['player_death','timeout']))
(a/'native.tar.gz').write_bytes(go('sh','-ec','tar czf - evidence/*.json evidence/*.in *.cpp native_runtime.h current.py final.py pool.json runner.py extra.py contrast.py tenacity.py current.log'))
