"""Generate offline, byte-pinned migration artifacts from public captured hashes."""
import sys,json,gzip,hashlib,collections
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/'tools'))
import item_stat_rounding as policy
from rounded_item_migration import generate
raw=(HERE/'preimages.json.gz').read_bytes();capture=json.loads(gzip.decompress(raw));files={}
for reverse,name in ((False,'forward.sql.gz'),(True,'rollback.sql.gz')):
 data=generate(capture,reverse).encode();packed=gzip.compress(data,mtime=0)
 (HERE/name).write_bytes(packed);files[name]=dict(sha256=hashlib.sha256(packed).hexdigest(),sql_sha256=hashlib.sha256(data).hexdigest(),sql_bytes=len(data))
catalog=json.loads(gzip.decompress((HERE/'catalog.json.gz').read_bytes()))['items'];counts=collections.Counter();bound=[];invalid=[]
for row in catalog:
 for f in policy.FIELDS:
  value=row[f];target=policy.rounded(value,f)
  if value!=target:counts[f]+=1
  if f in policy.PRIMARY and not -128<=value<=127:invalid.append(dict(id=row['id'],field=f,value=value))
  elif value>0 and target%5:bound.append(dict(id=row['id'],field=f,value=value))
summary=dict(status='candidate; not deployed',captured_utc=capture['captured_utc'],image=capture['image'],catalog_definitions=len(catalog),changed_definitions=len(capture['items']),field_counts=dict(sorted(counts.items())),preserved_native_boundaries=bound,preexisting_native_overflow=invalid,source_sha256=hashlib.sha256(raw).hexdigest(),files=files)
(HERE/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k not in ('preserved_native_boundaries','preexisting_native_overflow','files')}))
