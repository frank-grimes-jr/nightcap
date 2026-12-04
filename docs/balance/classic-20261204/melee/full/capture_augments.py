"""Fresh SELECT-only production acquisition evidence for the exact stress augments."""
import base64
import gzip
import importlib.util
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4]

def main():
    path=ROOT/'docs/items/classic-equipment-paths/capture.py'
    spec=importlib.util.spec_from_file_location('capture',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    old='AND i.id>0 AND i.id<200000 AND i.itemclass=0 AND i.slots>0 AND i.augtype=0 AND i.itemtype<>54'
    assert module.CODE.count(old)==1
    code=module.CODE.replace(old,'AND i.id IN (51904,80382,11602) AND NOT EXISTS(SELECT 1 FROM spawn2_disabled sd WHERE sd.spawn2_id=s.id AND sd.instance_id=0 AND sd.disabled<>0)')
    code=code[:code.index('ids=sorted(')]+"\nout=dict(captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),routes=routes,zones=table('zone','expansion=0 AND version=0'),content_flags=table('content_flags'))\nprint(base64.b64encode(gzip.compress(json.dumps(out,separators=(',',':')).encode(),mtime=0)).decode())\n"
    (HERE/'augment-route-query.py.txt').write_text(code)
    raw=base64.b64decode(module.remote(code,timeout=300).strip(),validate=True)
    data=json.loads(gzip.decompress(raw));assert {r['item'] for r in data['routes']}=={51904,80382,11602}
    (HERE/'augment-routes.json.gz').write_bytes(raw)
    print(json.dumps({'captured_utc':data['captured_utc'],'routes':len(data['routes'])}))

if __name__=='__main__':main()
