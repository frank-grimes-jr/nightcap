"""Same gear/controller with legal200-point frontal-Rogue AA priorities."""
import copy
import gzip
import json
from pathlib import Path
from make_cases import select
HERE=Path(__file__).resolve().parent
def main():
    cases=json.loads(gzip.decompress((HERE/'cases.json.gz').read_bytes()))
    cases=[copy.deepcopy(c) for c in cases if c['id'].startswith('war-pal-rog-') and c['aa_requested_budget']==200]
    assert len(cases)==80
    ranks,spent=select([1,3,9],200,frontal=True)
    assert all(r in ranks for r in (878,879,880,1539,1540,1541,4957,4958,4959))
    for c in cases:
        c['id']='frontal-priority-'+c['id'];c['aa_spent']=spent
        c['scope']='Legal200-point frontal solo priority: Seized Opportunity9, Triple Backstab3, current on-hit healing/defense; same gear and native controller'
        c['input']['builds'][0].update(aa_budget=spent,aa_rank_ids=ranks)
    (HERE/'frontal-cases.json.gz').write_bytes(gzip.compress(json.dumps(cases,separators=(',',':')).encode(),mtime=0))
    print(json.dumps({'cases':len(cases),'requested_budget':200,'actual_spent':spent,'rank_ids':ranks}))
if __name__=='__main__':main()
