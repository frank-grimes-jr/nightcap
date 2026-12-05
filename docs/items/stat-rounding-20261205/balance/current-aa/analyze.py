"""Assert actual coverage and summarize paired native results before export."""
import collections,hashlib,json
from pathlib import Path
R=Path('/tmp/nightcap-balance-current-aa-rounding-20261205')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def mean(p):return sum(x['amount']*x['count'] for x in p['outcomes'])/p['samples']
def main():
    receipt=json.loads((R/'matrix-result.json').read_bytes());cases=receipt['cases']
    assert len(cases)==len(set(cases))==36
    assert {x.removeprefix('before-') for x in cases if x.startswith('before-')}=={x.removeprefix('after-') for x in cases if x.startswith('after-')}
    rows=[];direct=[];pins={}
    for name in cases:
        path=R/'results'/(name+'.json');value=json.loads(path.read_bytes());pins[name]=dict(output_sha256=sha(path),input_sha256=sha(R/'results'/(name+'.input.json')))
        b=value['builds'][0];assert b['aa_spent']==200 and b['aa_remaining']==0
        if name.endswith('-direct'):
            direct.append(dict(case=name,profile=b['profile'],stats={k:b[k] for k in ['hp','mana','heal_amount','spell_damage','heroic_int','heroic_wis','aa_spent']},purchases=b['aa_purchases'],spells=[dict(spell_id=p['spell_id'],name=p['name'],mean=mean(p),raw_cast_ms=p['raw_cast_ms'],raw_mana=p['raw_mana'],effective_cast_ms=sorted(set(o['cast_ms'] for o in p['outcomes'])),samples=p['samples']) for p in b['spell_probes']]))
            continue
        e=value['encounter'];aa=e['activated_aa']['actions'];expected=625 if '-blaze-' in name else 300
        assert len(aa)==1 and aa[0]['started'] and aa[0]['ability_id']==expected
        damage=collections.Counter();healing=collections.Counter()
        for x in e['damage_ledger']:
            if x['depth']==0:damage[str(x['spell'])]+=max(0,x['hp_before']-x['hp_after'])
        for x in e['player_ledger']['healing']:healing[str(x['spell'])]+=max(0,x['healed'])
        rows.append(dict(case=name,result=e['result'],elapsed_ms=e['elapsed_ms'],damage_by_spell=dict(damage),healing_by_spell=dict(healing),aa=aa,final=e['trace'][-1]))
    pairs=[]
    for before in [x for x in direct if x['case'].startswith('before-')]:
        after=next(x for x in direct if x['case']==before['case'].replace('before-','after-',1))
        assert before['purchases']==after['purchases']
        for a,b in zip(before['spells'],after['spells']):
            assert a['spell_id']==b['spell_id'] and a['raw_cast_ms']==b['raw_cast_ms'] and a['raw_mana']==b['raw_mana']
            assert b['mean']>=a['mean'],'Direct spell/heal mean decreased'
        pairs.append(dict(profile=before['profile'],before=before['stats'],after=after['stats'],spells_before=before['spells'],spells_after=after['spells']))
    build=json.loads((R/'build-result.json').read_bytes());assert build['diagnostic_zone']==receipt['diagnostic_zone_sha256']==sha(R/'zone')
    receipt.update(complete=True,expected_count=36,baseline_zone=build['baseline_zone'],build_receipt_sha256=sha(R/'build-result.json'),case_hashes=pins,assertions=['36 unique complete paired cases','200 native-gated AA points per build','required AA cast start in all30 encounters; cast starts are not landed damage','unchanged raw Greater Healing mana/cast values and no direct mean reduction','matching paired AA purchases'],mana_blaze_landing_scope='All12 one-shot raid-pressure Blaze casts interrupted before damage; separate controlled native landing receipt required')
    (R/'analysis.json').write_text(json.dumps(dict(direct=pairs,encounters=rows),indent=2)+'\n')
    receipt['analysis_sha256']=sha(R/'analysis.json')
    (R/'matrix-result.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',complete=True,cases=len(cases),direct=pairs,outcomes=collections.Counter(x['result'] for x in rows))),flush=True)
if __name__=='__main__':main()
