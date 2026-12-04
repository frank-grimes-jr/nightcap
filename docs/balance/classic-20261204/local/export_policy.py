"""Export a separately guarded LocalDev plan; never normalize its click fields."""
import hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
sys.path.insert(0,str(ROOT/'tools'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    source=HERE.parent/'item-policy.json';capture=HERE/'preimage-differences.json'
    plan=json.loads(source.read_bytes());captured=json.loads(capture.read_bytes())
    assert {r['id'] for r in captured}=={610215,610338}
    approved={610215:{'casttime','casttime_','clickeffect','clicklevel','clicklevel2','clickname','clicktype','maxcharges'},610338:{'clicktype'}}
    for r in captured:
        key=str(r['id']);assert set(r['differences'])==approved[r['id']]
        before=plan['before'][key];local={}
        for field,value in r['local_full_row'].items():
            local[field]=None if value is None else int(value) if type(before[field]) is int else value
        assert set(local)==set(before) and local['Name']==before['Name']
        assert {f for f in before if before[f]!=local[f]}==approved[r['id']]
        plan['before'][key]=local;plan['after'][key]=dict(local,**plan['policy'][key])
    plan['environment_binding']={'environment':'local','source_policy_sha256':sha(source),'local_capture_sha256':sha(capture),'preserved_click_difference_ids':[610215,610338]}
    raw=(json.dumps(plan,sort_keys=True,indent=2)+'\n').encode();(HERE/'item-policy.json').write_bytes(raw)
    spec=importlib.util.spec_from_file_location('balance_migration',HERE.parent/'migration.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
    forward,rollback=g.generate(plan);files={}
    for name,data in [('forward.sql',forward),('rollback.sql',rollback)]:
        p=HERE/name;p.write_text(data,encoding='utf8');files[name]=sha(p)
    (HERE/'migration.json').write_text(json.dumps(dict(status='generated; not applied',policy_sha256=sha(HERE/'item-policy.json'),definitions=len(plan['policy']),files=files,**plan['environment_binding']),indent=2)+'\n')
if __name__=='__main__':main()
