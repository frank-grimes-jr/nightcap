"""Read-only exact noncorpse cache cohort for the maintenance-boundary audit."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
STAGE=HERE.parents[3]/'artifacts/classic-balance-20261204/local-release-v3'
sys.path.insert(0,str(STAGE))
import runtime as rt
rt.initialize(STAGE,lambda *args:None)
stamp='2026-11-27 15:08:45'
rows=rt.keep.zone_rows("WHERE created_at='"+stamp+"'")
assert len(rows)==314
assert rt.sql("SELECT COUNT(*) FROM zone_state_spawns WHERE created_at='"+stamp+"' AND is_corpse<>0")=='0'
with (HERE/'config-expiry-reviewed.json').open('x',encoding='utf8') as f:
    json.dump(dict(created_at_utc=stamp,rows=314,hashes=rows,fingerprint=rt.keep.row_fingerprint(rows)),f,indent=2)
    f.write('\n')
print('Pinned 314 noncorpse row hashes; no writes to server')
