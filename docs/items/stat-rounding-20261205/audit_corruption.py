import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'));from activate_job import remote
code='''import sys,json
from pathlib import Path
p=Path('/mnt/archive/item-stat-rounding-20261205/capture-support-v1');sys.path.insert(0,str(p))
from runtime import Runtime
cap=json.loads((p/'baseline.json').read_bytes());rt=Runtime(p,dict(environment='production',archive=str(p),baseline=cap['baseline'],helpers=cap['helpers']),lambda *a:None)
print(json.dumps(dict(columns=rt.sql("SHOW COLUMNS FROM items LIKE '%heroic%';"),values=rt.sql("SELECT COUNT(*),COALESCE(SUM(heroic_svcorrup<>0),0),COALESCE(SUM(heroic_svcorrup>0 AND MOD(heroic_svcorrup,5)<>0),0) FROM items WHERE id BETWEEN 1 AND 1048575 AND itemclass=0 AND (slots>0 OR augtype>0);"))))
'''
r=remote(code);Path(__file__).with_name('heroic-corruption-audit.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
