from setup import *
s=go('cat','extra.py').decode().replace("out=root/'evidence'","out=root/'extended'").replace("duration_ms=600000","duration_ms=900000")
s=s[:s.index('def batch')]+"""
def batch(i):
 for seed in range(1,4):
  for boss in bosses[::-1]:
   if boss<108509:continue
   for tier in [2,1]:call(1641 if i==12 else 900,i,tier,boss,seed,9)
with cf.ThreadPoolExecutor(2) as ex:list(ex.map(batch,[7,12]))
"""
put(b,t+'/long.py',s.encode())
s=go('cat','combined.py').decode().replace("sorted([*Path('evidence').glob('*.json'),*Path('rotations').glob('*.json')])","sorted(Path('extended').glob('*.json'))").replace('results.csv','extended.csv')
put(b,t+'/longreport.py',s.encode())
print(go('sh','-ec','mkdir extended;python3 long.py >long.log 2>&1;python3 longreport.py').decode())
o=a/'pass2'
(o/'extended.csv').write_bytes(go('cat','extended.csv'))
(o/'extended.tar.gz').write_bytes(go('sh','-ec','tar czf - extended/*.json extended/*.in long.py longreport.py'))
