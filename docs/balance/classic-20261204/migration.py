"""Generate full-row guarded forward/rollback SQL from the reviewed item policy."""
import hashlib
import json
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from thj_item_migration import migration

def generate(plan):
    keys=set(plan['policy'])
    assert keys and keys==set(plan['before'])==set(plan['after'])
    allowed={'hp','mana','healamt','spelldmg','heroic_str'}
    columns=sorted(next(iter(plan['before'].values())))
    pairs=[]
    for key in sorted(keys,key=int):
        before,after=plan['before'][key],plan['after'][key]
        assert before['id']==after['id']==int(key)
        delta={f:after[f] for f in before if before[f]!=after[f]}
        assert delta==plan['policy'][key] and set(delta)<=allowed
        assert all(v>=before[f] and v%5==0 for f,v in delta.items())
        pairs.append((before,after))
    return (migration(pairs,columns,procedure='nightcap_classic_balance_20261204'),
            migration([(b,a) for a,b in pairs],columns,procedure='nightcap_classic_balance_20261204_rollback'))

def main():
    raw=(HERE/'item-policy.json').read_bytes()
    plan=json.loads(raw)
    forward,rollback=generate(plan)
    receipt={'status':'generated; not applied','policy_sha256':hashlib.sha256(raw).hexdigest(),
             'definitions':len(plan['policy']),'files':{}}
    for name,sql in [('forward.sql',forward),('rollback.sql',rollback)]:
        payload=sql.encode()
        (HERE/name).write_bytes(payload)
        receipt['files'][name]=hashlib.sha256(payload).hexdigest()
    (HERE/'migration.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))

if __name__=='__main__':main()
