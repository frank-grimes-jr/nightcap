"""Run isolated fixed-policy native encounters with immutable source/input receipts."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

HERE=Path('/tmp/nightcap-balance-classic-20261204/melee-full')
ROOT=HERE.parent
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--smoke',action='store_true');parser.add_argument('--limit',type=int);parser.add_argument('--candidate',action='store_true');parser.add_argument('--stress',action='store_true');parser.add_argument('--focused-melee',action='store_true');parser.add_argument('--frontal',action='store_true')
    args=parser.parse_args();assert Path(__file__).resolve().parent==HERE
    config=json.loads((ROOT/'eqemu_config.json').read_bytes())['server'];db=config['database']
    assert db['host']=='nightcap-classic-balance-db-20261204' and db['db']=='nightcap_classic_balance_20261204' and db['username']=='classic_balance_261204'
    assert config['auto_database_updates']=='false' and 'content_database' not in config
    cases=json.loads(gzip.decompress((HERE/('frontal-cases.json.gz' if args.frontal else 'augment-stress-cases.json.gz' if args.stress else 'cases.json.gz')).read_bytes()))
    if args.smoke:
        cases=[c for c in cases if c['seed']==1 and c['aa_requested_budget']==200 and c['input']['encounter']['npc_id']==32040 and c['input']['encounter']['heal_spell'] in (9,15)]
    if args.focused_melee:cases=[c for c in cases if c['aa_requested_budget']==200 and c['input']['encounter']['combat_policy']!='caster_heal']
    if args.limit:cases=cases[:args.limit]
    manifest=json.loads((HERE/'build-results.json').read_bytes());binary=HERE/'diagnostic/zone'
    assert sha(binary)==manifest['diagnostic_zone']
    results=HERE/('results-frontal-priority' if args.frontal else 'results-augment-stress-v2' if args.stress else 'results-focused-melee-v2' if args.focused_melee else 'results-candidate' if args.candidate else 'results-baseline');results.mkdir(exist_ok=True)
    summaries=[];start=time.monotonic()
    for case in cases:
        used=binary
        if args.candidate and case['after']:
            candidate=json.loads((HERE/'candidate-build-results.json').read_bytes());used=HERE/'candidate/zone'
            assert sha(used)==candidate['diagnostic_zone']
        char=case['input']['builds'][0]['test_character_id'];assert char in (926001,926002,926003,926004)
        env=dict(os.environ,MYSQL_PWD=db['password'])
        subprocess.run(['mariadb','-NB','-h',db['host'],'-u',db['username'],db['db']],env=env,input=f'DELETE FROM timers WHERE char_id={char};',text=True,check=True,capture_output=True)
        source=ROOT/'full-encounter-input.json';dest=ROOT/'full-encounter-output.json'
        source.write_text(json.dumps(case['input']));input_pin=sha(source)
        log=results/(case['id']+'.log')
        with log.open('wb') as output:
            result=subprocess.run([str(used),'tests:balance',str(source),str(dest)],cwd=ROOT,
                env=dict(os.environ,NIGHTCAP_BALANCE_RNG_SEED=str(case['seed'])),stdout=output,stderr=subprocess.STDOUT,timeout=180)
        if result.returncode:
            raise RuntimeError(case['id']+' failed '+str(result.returncode)+'\n'+log.read_text(errors='replace')[-4000:])
        assert sha(source)==input_pin
        raw=dest.read_bytes();value=json.loads(raw);fight=value['encounter']
        (results/(case['id']+'.json.gz')).write_bytes(gzip.compress(raw,mtime=0))
        row=dict(id=case['id'],seed=case['seed'],after=case['after'],binary_sha256=sha(used),input_sha256=input_pin,
                 output_sha256=hashlib.sha256(raw).hexdigest(),result=fight['result'],elapsed_ms=fight['elapsed_ms'],
                 aa_spent=value['builds'][0]['aa_spent'],hp_end=fight['trace'][-1]['player_hp'],mana_end=fight['trace'][-1]['player_mana'])
        summaries.append(row);(results/'summary.json').write_text(json.dumps(summaries,indent=2)+'\n')
        print(json.dumps(row),flush=True)
    print(json.dumps(dict(completed=len(summaries),seconds=round(time.monotonic()-start,2))))
if __name__=='__main__':main()
