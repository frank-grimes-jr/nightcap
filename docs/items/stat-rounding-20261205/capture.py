"""Read-only public item catalog capture; no account, character or inventory queries."""
import sys,json,gzip,base64
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'))
from activate_job import remote,STAGE
CODE=f'''import importlib.util,json,sys,gzip,base64,datetime
from pathlib import Path
p=Path({STAGE!r});sys.path.insert(0,str(p))
spec=importlib.util.spec_from_file_location('previous',p/'release.py');op=importlib.util.module_from_spec(spec);spec.loader.exec_module(op);op.initialize()
fields=['id','Name','itemclass','slots','augtype','itemtype','hp','mana','healamt','spelldmg','ac','astr','asta','aagi','adex','awis','aint','acha','heroic_str','heroic_sta','heroic_agi','heroic_dex','heroic_wis','heroic_int','heroic_cha','heroic_mr','heroic_fr','heroic_cr','heroic_dr','heroic_pr','reclevel','reqlevel']
pairs=','.join(repr(f)+',`'+f+'`' for f in fields)
items=[json.loads(x) for x in op.sql('SELECT JSON_OBJECT('+pairs+') FROM items WHERE id>0 AND id<=1048575 AND itemclass=0 AND (slots>0 OR augtype>0) ORDER BY id;').splitlines()]
out=dict(captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),items=items,schema=op.sql('SHOW COLUMNS FROM items;'),image=op.r.compact('game')['image_id'])
print(json.dumps(base64.b64encode(gzip.compress(json.dumps(out,separators=(',',':')).encode(),mtime=0)).decode()))
'''
if __name__=='__main__':
 raw=base64.b64decode(remote(CODE));(HERE/'catalog.json.gz').write_bytes(raw);d=json.loads(gzip.decompress(raw));print(json.dumps(dict(items=len(d['items']),image=d['image'])))
