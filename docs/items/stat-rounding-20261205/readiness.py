import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'))
from activate_job import remote
code='''import sys,json,shutil
from pathlib import Path
p=Path('/mnt/archive/item-stat-rounding-20261205/capture-support-v1');sys.path.insert(0,str(p))
from runtime import Runtime
cap=json.loads((p/'baseline.json').read_bytes());m=dict(environment='production',archive='/mnt/archive/item-stat-rounding-20261205',baseline=cap['baseline'],helpers=cap['helpers'],cache_bytes=cap['cache_bytes']);rt=Runtime(p,m,lambda *a:None)
tables="'items','rule_sets','rule_values','variables','logsys_categories','content_flags','zone','instance_list','discord_webhooks'"
clone=int(rt.sql("SELECT COALESCE(SUM(data_length+index_length),0) FROM information_schema.tables WHERE table_schema='peq' AND table_name IN ("+tables+")"))
print(json.dumps(dict(root_free=shutil.disk_usage(rt.root).free,archive_free=shutil.disk_usage(rt.archive).free,public_bytes=clone,root_required=max(1200*1024**2,2*clone+1024**3),players=rt.players())))
'''
print(json.dumps(remote(code)))
