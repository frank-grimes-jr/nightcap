"""Refresh the previously verified crafted and quest item rows without rewriting history."""
import base64,gzip,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
s=importlib.util.spec_from_file_location('stock_capture',ROOT/'docs/items/classic-equipment-paths/capture.py')
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
policy=json.loads((ROOT/'docs/items/classic-equipment-paths/policy.json').read_bytes())['families']
ids=[int(k)+200000*t for k in policy for t in range(4)]
code=m.CODE.split('pairs=[')[0]+'ids='+repr(ids)+';items=[]\n'
code+="for start in range(0,len(ids),300):items+=table('items','id IN ('+','.join(map(str,ids[start:start+300]))+')')\n"
code+="out=dict(items=items,captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())\nprint(base64.b64encode(gzip.compress(json.dumps(out,separators=(',',':')).encode(),mtime=0)).decode())"
raw=base64.b64decode(m.remote(code,timeout=300).strip(),validate=True)
(HERE/'equipment-paths.json.gz').write_bytes(raw)
print(json.dumps(dict(items=len(json.loads(gzip.decompress(raw))['items']))))
