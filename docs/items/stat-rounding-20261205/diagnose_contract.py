"""Read-only compact diagnosis of the retained test contract failure."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
stage=ROOT/'artifacts/stat-rounding-20261205/release-local-v1'
sys.path.insert(0,str(stage))
import release
from runtime import Runtime
rt=Runtime(stage,release.manifest(),lambda *a:None)
checks=json.loads((stage/'runtime-contract.json').read_bytes())
result={}
for family,entries in checks.items():
 query='SET SESSION group_concat_max_len=1048576; SET SESSION max_session_mem_used=134217728; START TRANSACTION READ ONLY;\n'+';\n'.join(row['sql'] for row in entries)+';\nROLLBACK;'
 actual=rt.sql(query).splitlines();assert len(actual)==len(entries)
 result[family]=dict(checks=len(entries),mismatches=[dict(label=r['label'],expected=r['expected'],actual=v) for r,v in zip(entries,actual) if r['expected']!=v])
(HERE/'contract-failure.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
