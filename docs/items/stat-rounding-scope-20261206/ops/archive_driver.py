"""Run the reviewed, exact closed-fixture archival scope and retain its receipts."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
from production_transport import ROOT,remote

def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=('inspect','compress','retire','restore'));p.add_argument('--plan-sha256')
    args=p.parse_args();source=Path(__file__).with_name('archive_fixture.py');raw=source.read_bytes()
    committed=subprocess.check_output(['git','show','HEAD:'+source.relative_to(ROOT).as_posix()],cwd=ROOT)
    assert raw.replace(b'\r\n',b'\n')==committed.replace(b'\r\n',b'\n')
    argv=['archive_fixture.py',args.action]+(['--plan-sha256',args.plan_sha256] if args.plan_sha256 else [])
    code=f'''import base64,hashlib,json,sys
raw=base64.b64decode({base64.b64encode(raw).decode()!r});assert hashlib.sha256(raw).hexdigest()=={hashlib.sha256(raw).hexdigest()!r}
ns={{'__name__':'scope_fixture_archiver'}};exec(compile(raw,'archive_fixture.py','exec'),ns)
sys.argv={argv!r};ns['main']()
if {args.action!r}!='inspect':
 name={{'compress':'compressed-verified.json','retire':'retained.json','restore':'restored.json'}}[{args.action!r}]
 print((ns['ARCHIVE']/name).read_text())
'''
    value=remote(code,timeout=1800)
    value['helper_sha256']=hashlib.sha256(raw).hexdigest()
    target=ROOT/'docs/items/stat-rounding-scope-20261206'/('fixture-archive-'+args.action+'.json')
    with target.open('x',encoding='utf8') as f:json.dump(value,f,indent=2);f.write('\n')
    print(json.dumps(value))

if __name__=='__main__':main()
