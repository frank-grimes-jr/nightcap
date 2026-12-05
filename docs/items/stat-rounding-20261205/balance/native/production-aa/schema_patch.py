"""Preserve original proofs while aligning metadata with paired-package schema."""
import hashlib,json,shutil
from pathlib import Path
N=Path('/tmp/nightcap-stat-rounding-aa-20261205')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for name in ('build.json','aa-item-layout-receipt.json'):
    p=N/name;snapshot=N/('before-schema-'+name)
    if not snapshot.exists():shutil.copyfile(p,snapshot)
p=N/'aa-item-layout-receipt.json';r=json.loads(p.read_bytes())
assert r['zone_sha256']=='1e116cbbc9bde7ac1ba580d737704d078cd6e89b130f9fbff479e1fcd026feef'
r['paired_zone_sha256']=r['zone_sha256']
r['receipt_before_schema_correction_sha256']=sha(N/'before-schema-aa-item-layout-receipt.json')
r['schema_correction_source_sha256']=sha(N/'schema_patch.py')
p.write_text(json.dumps(r,indent=2)+'\n')
