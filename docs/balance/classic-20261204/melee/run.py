"""One paired native offensive case per process; no retained-entity contamination."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import time
R=Path('/tmp/nightcap-balance-classic-20261204')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--limit',type=int);ap.add_argument('--seed',type=int);ap.add_argument('--policy');ap.add_argument('--name',default='baseline');ap.add_argument('--combined',action='store_true');args=ap.parse_args()
    config=json.loads((R/'eqemu_config.json').read_bytes())['server'];db=config['database']
    assert db['db']=='nightcap_classic_balance_20261204' and db['host']=='nightcap-classic-balance-db-20261204' and config['auto_database_updates']=='false'
    inputs=json.loads((R/'melee-input.json').read_bytes())
    if args.policy:
        policy=json.loads((R/args.policy).read_bytes());inputs['policy']=policy.get('policy',policy)
        inputs['policy']={k:v if 'stats' in v else {'stats':v} for k,v in inputs['policy'].items()}
    cases=inputs.pop('melee_cases');inputs['cases']=[]
    if args.seed:cases=[c for c in cases if c['seed']==args.seed]
    if args.limit:cases=cases[:args.limit]
    binary=R/'diagnostic-melee/zone';build=json.loads((R/'build-results-melee.json').read_bytes());expected=build['diagnostic_zone']
    assert sha(binary)==expected
    combined=json.loads((R/'combined-build-results.json').read_bytes()) if args.combined else None
    output=R/'melee-results'/args.name;output.mkdir(parents=True,exist_ok=True)
    rows=[];receipts=[];start=time.monotonic()
    for c in cases:
        source=R/'melee-case-input.json';dest=R/'melee-case-output.json'
        source.write_text(json.dumps(dict(inputs,melee_cases=[c])));pin=sha(source)
        log=output/(c['id']+'.log')
        assert sha(binary)==expected,'Diagnostic changed during matrix'
        pair=[]
        for arm in (('before','after') if args.combined else ('both',)):
            used=R/'combined'/('diagnostic-'+arm)/'zone' if args.combined else binary
            pinned=sha(used)
            if args.combined:assert pinned in combined['diagnostics'].values(), 'Unpinned combined diagnostic'
            with log.open('ab') as f:
                done=subprocess.run([str(used),'tests:balance',str(source),str(dest)],cwd=R,stdout=f,stderr=subprocess.STDOUT,timeout=120)
            if done.returncode:raise RuntimeError(c['id']+' failed\n'+log.read_text(errors='replace')[-2500:])
            value=json.loads(dest.read_bytes());rows_arm=value['melee_cases'];assert len(rows_arm)==2
            for row in rows_arm:
                if arm=='both' or row['stage']==arm:
                    row['binary_sha256']=pinned;pair.append(row)
        assert len(pair)==2
        rows.extend(pair);receipts.append(dict(id=c['id'],input_sha256=pin,output_sha256=sha(dest)))
        (output/'results.json.gz').write_bytes(gzip.compress(json.dumps(rows,separators=(',',':')).encode(),mtime=0))
        (output/'receipt.json').write_text(json.dumps(dict(binary_sha256=combined['diagnostics'] if args.combined else expected,input_cases=receipts,rows=len(rows),wall_seconds=round(time.monotonic()-start,2)),indent=2)+'\n')
        if len(receipts)%20==0:print(args.name,len(receipts),'pairs',flush=True)
    print(json.dumps(dict(name=args.name,completed=len(receipts),rows=len(rows),seconds=round(time.monotonic()-start,2))))
if __name__=='__main__':main()
