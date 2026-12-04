from pathlib import Path
import importlib.util,gzip,json,base64
ROOT=Path(__file__).resolve().parents[3]
p=ROOT/'docs/items/classic-equipment-paths/capture.py'
s=importlib.util.spec_from_file_location('previous_capture',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
code=m.CODE.replace("out=dict(captured_utc=", "out=dict(rules=table('rule_values'),captured_utc=")
raw=base64.b64decode(m.remote(code,timeout=300).strip(),validate=True)
(Path(__file__).resolve().parent/'production.json.gz').write_bytes(raw)
d=json.loads(gzip.decompress(raw));print(json.dumps({k:len(v) if isinstance(v,list) else v for k,v in d.items()}))
