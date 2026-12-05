import sys,json,gzip,collections
from pathlib import Path
sys.path.insert(0,'tools');import item_stat_rounding as p
rows=json.loads(gzip.decompress(Path('docs/items/stat-rounding-20261205/catalog.json.gz').read_bytes()))['items'];bad=[];changed=collections.Counter();exceptions=[]
for r in rows:
 for f in p.FIELDS:
  try:v=p.rounded(r[f],f)
  except ValueError:bad.append((r['id'],r['Name'],f,r[f]));continue
  if v!=r[f]:changed[f]+=1
  if r[f]>0 and v%5:exceptions.append((r['id'],f,v))
print('rows',len(rows),'changed',dict(changed),'invalid native values',len(bad),'bounded exceptions',len(exceptions));print('invalid examples',bad[:8]);print('exception examples',exceptions[:8])
