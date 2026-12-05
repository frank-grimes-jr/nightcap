"""Extract only synthetic public loadouts; no observed player equipment."""
import copy,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
    old=json.loads(Path('E:/EQ_Local_Dev/artifacts/stat-rounding-20261205/balance/input.json').read_bytes())
    aug=next(c for c in old['pressure'] if c['id'].startswith('aug-healing-1-raid-palwar-aa0-spell17-seed1'))
    caster=copy.deepcopy(next(c for c in old['full'] if c['id'].startswith('war-clr-wiz'))['input'])
    b=dict(profile='aug-palwar',tier='Public raid healing augments',classes=aug['classes'],level=50,race=1,deity=aug['deity'],creation=aug['base_stats'],test_character_id=926991,equipment=[dict(slot=s,id=i,augments=[dict(socket=k,id=a) for k,a in enumerate(aa) if a]) for s,i,aa in aug['slots']],aa_budget=0,aa_rank_ids=[],item_policy={})
    wiz=copy.deepcopy(b);wiz.update(profile='aug-palwarwiz',classes=[3,1,12],test_character_id=926992)
    cb=caster['builds'][0];cb.update(aa_budget=0,aa_rank_ids=[],test_character_id=926993)
    builds=[b,wiz,cb]
    used={x for build in builds for row in build['equipment'] for x in [row['id']]+[a['id'] for a in row['augments']]}
    out=dict(builds=builds,vectors={str(i):old['vectors'][str(i)] for i in sorted(used)},encounter=caster['encounter'])
    out['encounter'].pop('preparation',None)
    (HERE/'inputs.json').write_text(json.dumps(out,indent=2)+'\n')
    print('Prepared three public-only synthetic legal-loadout candidates; native equip gate required')
if __name__=='__main__':main()
