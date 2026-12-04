"""Run a pinned diagnostic from its private fixture; retain output/log fingerprints."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

R=Path('/tmp/nightcap-balance-classic-20261204')


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['smoke','full','melee','augment','controls'])
    p.add_argument('code',choices=['baseline','candidate'])
    p.add_argument('--tag',default='')
    p.add_argument('--fresh-pairs',action='store_true',help='Start a separate native process for every paired case')
    p.add_argument('--jobs',type=int,choices=range(1,5),default=1)
    p.add_argument('--combined',action='store_true',help='Use the final effects+special_attacks code pair')
    a=p.parse_args()
    assert Path(__file__).resolve().parent==R
    config=json.loads((R/'eqemu_config.json').read_bytes())['server']
    db=config['database']
    assert db['host']=='nightcap-classic-balance-db-20261204' and db['db']=='nightcap_classic_balance_20261204'
    assert db['username']=='classic_balance_261204' and config['auto_database_updates']=='false' and 'content_database' not in config
    if a.combined:
        arm='before' if a.code=='baseline' else 'after'
        binary=R/'combined'/('diagnostic-'+arm)/'zone'
        manifest=json.loads((R/'combined-build-results.json').read_bytes());expected=manifest['diagnostics'][arm]
    else:
        binary=R/'diagnostic/zone' if a.code=='baseline' else R/'healing/diagnostic-after/zone'
        manifest=json.loads((R/('build-results.json' if a.code=='baseline' else 'healing-build-results.json')).read_bytes())
        expected=manifest['diagnostic_zone'] if a.code=='baseline' else manifest['diagnostics']['after']
    assert sha(binary)==expected,'Diagnostic executable drift'
    source=R/({'smoke':'smoke-input.json','full':'input.json','melee':'melee-input.json','augment':'augment-input.json','controls':'controls-input.json'}[a.mode])
    stem=a.mode+('-'+a.tag if a.tag else '')+'-'+a.code
    result=R/(stem+'-results.json')
    log=R/(stem+'.log')
    before=sha(source)
    start=time.monotonic()
    pair_receipts=[]
    with log.open('wb') as stream:
        if not a.fresh_pairs:
            completed=subprocess.run([str(binary),'tests:balance',str(source),str(result)],cwd=R,stdout=stream,stderr=subprocess.STDOUT,timeout=3600)
            if completed.returncode:raise RuntimeError('Native measurement failed '+str(completed.returncode)+'\n'+log.read_text(errors='replace')[-5000:])
        else:
            data=json.loads(source.read_bytes());joined={};kinds=('cases','defense_cases','offense_cases','healing_controls','melee_cases')
            signature=binary.stat();pins=(signature.st_ino,signature.st_size,signature.st_mtime_ns)
            jobs=[(kind,case) for kind in kinds for case in data.get(kind,[])]
            def run_pair(job):
                    number,(kind,case)=job
                    signature=binary.stat();assert pins==(signature.st_ino,signature.st_size,signature.st_mtime_ns),'Diagnostic changed during matrix'
                    one=dict(data)
                    for name in kinds:one[name]=[]
                    one[kind]=[case]
                    single_input=R/(stem+'-pair-'+str(number)+'-input.json');single_output=R/(stem+'-pair-'+str(number)+'-output.json')
                    single_log=R/(stem+'-pair-'+str(number)+'.log')
                    single_input.write_text(json.dumps(one))
                    with single_log.open('wb') as pair_log:
                        completed=subprocess.run([str(binary),'tests:balance',str(single_input),str(single_output)],cwd=R,stdout=pair_log,stderr=subprocess.STDOUT,timeout=180)
                    if completed.returncode:raise RuntimeError('Native pair failed '+case['id']+'\n'+single_log.read_text(errors='replace')[-5000:])
                    row=json.loads(single_output.read_bytes())
                    receipt={'kind':kind,'id':case['id'],'input_sha256':sha(single_input),'output_sha256':sha(single_output)}
                    return row,receipt
            with ThreadPoolExecutor(max_workers=a.jobs) as pool:
                for row,receipt in pool.map(run_pair,enumerate(jobs)):
                    for name,value in row.items():
                        if name in kinds:joined.setdefault(name,[]).extend(value)
                        elif name not in joined:joined[name]=value
                        else:assert joined[name]==value,('Pair metadata drift',name)
                    pair_receipts.append(receipt)
                    if len(pair_receipts)%20==0:
                        (R/(stem+'-results.json.partial')).write_text(json.dumps(joined))
                        print('Completed '+str(len(pair_receipts))+' fresh native pairs',flush=True)
            result.write_text(json.dumps(joined))
    assert sha(source)==before
    rows=json.loads(result.read_bytes())
    receipt={'mode':a.mode,'tag':a.tag,'combined_code':a.combined,'fresh_process_per_pair':a.fresh_pairs,'jobs':a.jobs,'code':a.code,'binary_sha256':expected,'input_sha256':before,'result_sha256':sha(result),
             'elapsed_wall_seconds':round(time.monotonic()-start,2),
             'counts':{k:len(v) for k,v in rows.items() if isinstance(v,list)},'gameplay_acceptance':'open'}
    (R/(stem+'-receipt.json')).write_text(json.dumps(receipt,indent=2)+'\n')
    if pair_receipts:(R/(stem+'-pair-receipts.json')).write_text(json.dumps(pair_receipts,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
