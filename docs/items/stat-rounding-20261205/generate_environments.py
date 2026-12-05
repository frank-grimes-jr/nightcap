"""Regenerate SQL from each fresh environment capture; public content only."""
import sys,json,gzip,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/'tools'));from rounded_item_migration import generate
art=ROOT/'artifacts/stat-rounding-20261205'
for env,version in [('local','v2'),('production','v1')]:
 capture=art/(env+'-preimages-'+version+'.json.gz');data=json.loads(gzip.decompress(capture.read_bytes()));receipt={}
 for reverse,action in [(False,'forward'),(True,'rollback')]:
  raw=generate(data,reverse).encode();path=art/(env+'-'+action+'.sql.gz');path.write_bytes(gzip.compress(raw,mtime=0));receipt[action]=hashlib.sha256(path.read_bytes()).hexdigest()
 print(json.dumps(dict(environment=env,definitions=len(data['items']),sql=receipt)))
