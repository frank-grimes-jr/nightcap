"""Exact reviewed three-directory retention scope, using unchanged guarded logic."""
import argparse,base64,hashlib,json,sys
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
PLAN='81d34f80acbe1b94ee62d289dee45ccbbac4ac1e894e3be99ccfb00c8d84293e'
NAMES=('classic-equipment-paths-20261121-candidate-v3','guise-all-classes-20261120-v1','hailstone-preview-20261122')
HELPER='d04a457193480492516848726e16c86a0d6d72957dcc9c9f725ec05a1fbb2d99'

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('copy','switch'));a=p.parse_args()
    target=HERE/('retention-extra-v7-'+a.action+'.json');assert not target.exists()
    source=(HERE/'retention_candidates_remote.py').read_bytes()
    pin=hashlib.sha256(source).hexdigest();assert pin==HELPER
    payload=base64.b64encode(source).decode()
    code=f'''import base64
ns={{'__name__':'retention_extra_v7'}}
exec(compile(base64.b64decode({payload!r}),'retention_candidates_remote.py','exec'),ns)
ns['REFERENCES']=(ns['BASE']/'release-production-v7/manifest.json',ns['BASE']/'release-production-v7/baseline-capture.json')
ns['ARCHIVE']=ns['BASE']/'retained-extra-v7'
ns['NAMES']={NAMES!r}
ns['main']({a.action!r},{PLAN!r})
'''
    sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'))
    from activate_job import remote
    value=remote(code);assert value['plan_sha256']==PLAN
    value.update(script_sha256=pin,driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    with target.open('x',encoding='utf8') as f:json.dump(value,f,indent=2);f.write('\n')
    print(json.dumps(value))

if __name__=='__main__':main()
