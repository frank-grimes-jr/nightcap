"""Read-only hashed full-row preimages; compact stat vectors, no player data."""
import sys,json,gzip,base64
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tools'));import item_stat_rounding as policy
sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'))
from activate_job import remote,STAGE
CODE=f'''import importlib.util,json,sys,gzip,base64,datetime,re
from pathlib import Path
p=Path({STAGE!r});sys.path.insert(0,str(p))
spec=importlib.util.spec_from_file_location('previous',p/'release.py');op=importlib.util.module_from_spec(spec);spec.loader.exec_module(op);op.initialize()
columns=sorted(x.split('\\t')[0] for x in op.sql('SHOW COLUMNS FROM items;').splitlines())
assert all(re.fullmatch('[A-Za-z_][A-Za-z0-9_]*',c) for c in columns)
expressions={ {f:policy.expression(f) for f in sorted(policy.FIELDS)}!r}
def fingerprint(after):
 parts=["IFNULL(HEX(CAST("+(expressions[c] if after and c in expressions else '`'+c+'`')+" AS CHAR CHARACTER SET utf8mb4)),'NULL')" for c in columns]
 return "SHA2(CONCAT_WS('|',"+','.join(parts)+'),256)'
fields=['id','Name','itemclass','slots','augtype']+sorted(expressions)
pairs=','.join(repr(f)+',`'+f+'`' for f in fields)+",'before_hash',CONVERT("+fingerprint(False)+" USING utf8mb4),'after_hash',CONVERT("+fingerprint(True)+" USING utf8mb4)"
where='id BETWEEN 1 AND 1048575 AND itemclass=0 AND (slots>0 OR augtype>0) AND ('+' OR '.join('`'+f+'`<>('+v+')' for f,v in expressions.items())+')'
items=[json.loads(x) for x in op.sql('SET NAMES utf8mb4; SELECT JSON_OBJECT('+pairs+') FROM items WHERE '+where+' ORDER BY id;').splitlines()]
out=dict(captured_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),columns=columns,items=items,image=op.r.compact('game')['image_id'])
print(json.dumps(base64.b64encode(gzip.compress(json.dumps(out,separators=(',',':')).encode(),mtime=0)).decode()))
'''
if __name__=='__main__':
 raw=base64.b64decode(remote(CODE));(HERE/'preimages.json.gz').write_bytes(raw);d=json.loads(gzip.decompress(raw));print(json.dumps(dict(changed_items=len(d['items']),columns=len(d['columns']),image=d['image'])))
