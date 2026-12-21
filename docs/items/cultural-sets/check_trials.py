"""Verify paired synthetic fights independently of the encounter worker."""
import hashlib
import json
from pathlib import Path
from collections import Counter, defaultdict

root=Path(__file__).resolve().parent
def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def verify():
    trials=json.loads((root/'trials.json').read_bytes())
    proof=json.loads((root/'fixtures.json').read_bytes())
    arms=defaultdict(dict)
    assert len(trials['rows'])==180
    survival=Counter()
    for row in trials['rows']:
        profile=trials['profiles'][row['gear']+str(row['pace'])]
        rec=proof[row['match']]
        assert digest([rec['inputs'],profile])==row['match']
        assert rec['inputs']['encounter']['npc_id']==row['npc']
        assert row['seed'] in (11,12,13) and row['npc'] in (108509,108510)
        source=rec['inputs']['builds'][0]
        costs=proof[row['aa_record']]
        assert digest(costs)==row['aa_record'] and source['aa_rank_ids']==costs['allowed']
        assert [v[0] for v in costs['ranks']]==profile['aa']
        assert len(set(profile['aa']))==len(profile['aa']) and set(profile['aa'])<=set(costs['allowed'])
        assert sum(v[1] for v in costs['ranks'])==profile['spent']==3402<=source['aa_budget']
        assert len(row['heals'])==len(row['proc_ms'])
        assert sum(h['healed'] for h in row['heals'])==row['proc_healed']
        last=None
        for absolute,heal in zip(row['proc_ms'],row['heals']):
            relative=absolute-row['combat_start_ms']
            assert relative==heal['ms'] and 0<=relative<=row['elapsed']
            assert last is None or relative-last>=12000
            last=relative
            assert heal['requested']==120 and 0<=heal['healed']<=120
            assert any(i['ms']==relative and i['lost_hp']>0 and i['spell']==65535 for i in row['hits'])
            assert row['pieces']>=8 and profile['deity']==208 and row['arm'] in ('set','peak','plain')
        assert row['upgrades']==(8 if row['arm']=='peak' and row['gear']=='raid' else 0)
        assert row['last_hp']==row['terminal']['player_hp'] and row['last_npc']==row['terminal']['npc_hp']
        assert row['survived']==(row['result']=='npc_death' and row['last_hp']>0)
        group=arms[(row['match'],row['seed'],row['pace'])]
        assert row['arm'] not in group
        group[row['arm']]=row
        if row['gear']=='marr':
            survival[row['arm']]+=int(row['survived'])
    assert survival==Counter(stats=7,set=10,noheal=10,old=0)
    assert len(arms)==66
    for group in arms.values():
        gear=next(iter(group.values()))['gear']
        if 'peak' in group:
            assert set(group)=={'plain','peak'}
            if gear=='raid':
                assert group['peak']['mana']-group['plain']['mana']==160
                continue
        elif gear!='kit':
            assert set(group)==({'stats','old','set','noheal'} if gear=='marr' else {'stats','old','set'})
            continue
        else:
            assert set(group)=={'old','set'}
        assert len({digest(dict(v,arm='control')) for v in group.values()})==1
    print('Verified 180 trials and 66 matched groups',dict(survival))

if __name__=='__main__':
    verify()
