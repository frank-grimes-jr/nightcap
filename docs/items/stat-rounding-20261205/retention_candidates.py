"""Explicit retention driver; inspect performs no remote filesystem writes."""
import argparse
import base64
import hashlib
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('inspect','copy','switch'))
    parser.add_argument('--plan-sha256')
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if args.action in ('copy','switch'):
        assert args.plan_sha256 and len(args.plan_sha256)==64
        int(args.plan_sha256,16)
    output=args.output or HERE/('retention-candidates-'+args.action+'.json')
    assert not output.exists(),'Existing local receipt: choose a new read-only inspection filename; never replay a mutation'
    sys.path.insert(0,str(ROOT/'docs/balance/classic-20261204/release'))
    from activate_job import remote
    source=(HERE/'retention_candidates_remote.py').read_bytes()
    payload=base64.b64encode(source).decode()
    arguments=[args.action]+([args.plan_sha256] if args.plan_sha256 else [])
    code=f"import base64,sys;sys.argv={['retention_candidates_remote.py',*arguments]!r};exec(compile(base64.b64decode({payload!r}),'retention_candidates_remote.py','exec'))"
    result=remote(code)
    result['script_sha256']=hashlib.sha256(source).hexdigest()
    with output.open('x',encoding='utf8') as stream:
        json.dump(result,stream,indent=2);stream.write('\n')
    print(json.dumps(result))


if __name__=='__main__': main()
