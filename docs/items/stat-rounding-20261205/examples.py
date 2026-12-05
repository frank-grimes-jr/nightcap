import sys,gzip,json
from pathlib import Path
sys.path.insert(0,'tools');import item_stat_rounding as p
here=Path('docs/items/stat-rounding-20261205');catalog={r['id']:r for r in json.loads(gzip.decompress((here/'catalog.json.gz').read_bytes()))['items']}
examples=[]
for ident in [204854,404854,204852,960404,960296,940225,940281]:
 row=catalog[ident];after=p.apply(row);examples.append(dict(id=ident,name=row['Name'],changes={f:[row[f],after[f]] for f in sorted(p.FIELDS) if row[f]!=after[f]}))
(here/'examples.json').write_text(json.dumps(examples,indent=2)+'\n');print(json.dumps(examples[:5],indent=2))
