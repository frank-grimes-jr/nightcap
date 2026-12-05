"""Read-only immediate production readiness; does not create an activation intent."""
import json
from activate_job import HERE,remote,STAGE
code=f'''import importlib.util,json,shutil,sys
from pathlib import Path
p=Path({STAGE!r});sys.path.insert(0,str(p))
spec=importlib.util.spec_from_file_location('candidate',p/'release.py');op=importlib.util.module_from_spec(spec);spec.loader.exec_module(op);op.initialize()
counts=op.sql("SELECT COUNT(*),SUM(is_corpse<>0) FROM zone_state_spawns WHERE created_at<NOW()-INTERVAL 7 DAY;").split('\\t')
boundary=op.sql("SELECT COUNT(*) FROM zone_state_spawns WHERE created_at BETWEEN NOW()-INTERVAL 7 DAY AND NOW()-INTERVAL 7 DAY+INTERVAL 10 MINUTE;")
print(json.dumps(dict(players=op.op.a.prior.players(),root_free=shutil.disk_usage(op.ROOT).free,
 required_root=1536*1024**2,expiry_boundary=int(boundary),expired_rows=counts[0],expired_corpses=counts[1],
 image=op.r.compact('game')['image_id'],gateway_running=op.r.compact('gateway')['running'],
 activation_requested=(p/'activation-request.json').exists())))
'''
result=remote(code)
(HERE/'immediate-readiness.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps(result))
