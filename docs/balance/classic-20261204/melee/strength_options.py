"""Diagnostic-only hSTR options on currently worn, verified stock STR gear."""
import copy
import gzip
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;ROOT=BASE.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from thj_stock_scaling import stock
def main():
    data=json.loads(gzip.decompress((BASE/'production.json.gz').read_bytes()));items={r['id']:r for r in data['items']}
    gear=json.loads((HERE/'profiles.json').read_bytes());used={r[1] for p in gear for r in p['slots']}
    policy=json.loads((BASE/'item-policy.json').read_bytes())['policy'];original=stock();report={}
    options={'gear_only':(0,0,0,0),'strength_a':(5,10,15,20),'strength_b':(0,5,10,15),'strength_c':(5,5,10,15),'strength_d':(5,5,10,10)}
    for name,floors in options.items():
        candidate=copy.deepcopy(policy)
        for ident in used:
            base=ident%200000;tier=ident//200000
            if base not in original or tier not in (0,1,2,3) or original[base]['astr']<5:continue
            value=max(items[ident]['heroic_str'],candidate.get(str(ident),{}).get('heroic_str',0),floors[tier])
            if value!=items[ident]['heroic_str']:candidate.setdefault(str(ident),{})['heroic_str']=value
        (HERE/(name+'.json')).write_text(json.dumps(dict(scope='DIAGNOSTIC ONLY, not an approved gameplay policy',policy=candidate),indent=2)+'\n')
        report[name]=[{"id":p['id'],"before":p['item_totals']['heroic_str'],"after":sum(candidate.get(str(r[1]),{}).get('heroic_str',items[r[1]]['heroic_str']) for r in p['slots'])} for p in gear]
    (HERE/'strength-options.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:[r for r in v if r['id'].endswith(('palwar-shield','war_monk-dual'))] for k,v in report.items()}))
if __name__=='__main__':main()
