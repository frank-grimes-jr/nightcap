"""Four separate native Mana Blaze landings, with the raid matrix retained."""
import json,subprocess
from pathlib import Path
import run
R=run.R
def main():
    inp=json.loads((R/'selected.json').read_bytes());rows=[];cases=[]
    for arm,expected in [('before','after'),('after','before')]:
        for ident,v in inp['vectors'].items():
            actual=json.loads(run.sql('SELECT JSON_OBJECT('+','.join("'"+k+"',`"+k+'`' for k in v[expected])+') FROM items WHERE id='+ident+';'))
            assert actual==v[expected],'Unexpected isolated fixture vector'
            run.sql('UPDATE items SET '+','.join('`'+k+'`='+str(x) for k,x in v[arm].items())+' WHERE id='+ident+';')
        with (R/('controlled-'+arm+'-cache.log')).open('wb') as f:p=subprocess.run([str(R/'shared_memory')],cwd=R,stdout=f,stderr=subprocess.STDOUT,timeout=300)
        assert p.returncode==0
        for b in inp['builds']:
            if 12 not in b['classes']:continue
            name=arm+'-'+b['profile']+'-mana-blaze';value=run.native(name,dict(builds=[b],aa_probe=dict(offensive_probe=True,rank_id=4917)))
            probe=value['aa_probe'];build=value['builds'][0]
            assert build['aa_spent']==200 and any(a['rank_id']==4917 for a in build['aa_purchases'])
            assert len(probe['actions'])==1 and probe['actions'][0]['started']
            landed=[e for e in probe['damage_ledger'] if e['spell']==11070 and e['depth']==0 and e['hp_before']>e['hp_after']]
            assert len(landed)==1,'Expected one actual native Mana Blaze landing'
            hit=landed[0];before=probe['trace'][0];at=next(s for s in probe['trace'] if s['ms']==hit['ms'])
            spent=before['mana']-at['mana'];damage=hit['hp_before']-hit['hp_after']
            assert spent==before['max_mana']*40//100,'Native cost differs from forty percent of maximum mana'
            assert damage==spent*48//10,'Native landed damage differs from rank3 factor4.8'
            casts=[e for e in probe['events'] if e['type']=='begin_cast' and e['spell']==11070]
            assert len(casts)==1
            rows.append(dict(case=name,profile=b['profile'],max_mana=before['max_mana'],mana_spent=spent,damage=damage,landing_ms=hit['ms'],begin_ms=casts[0]['ms'],raw_cast_ms=casts[0]['raw_cast_ms'],aa_spent=build['aa_spent'],input_sha256=run.sha(R/'results'/(name+'.input.json')),output_sha256=run.sha(R/'results'/(name+'.json'))));cases.append(name)
    for before in rows[:2]:
        after=next(x for x in rows[2:] if x['profile']==before['profile'])
        assert after['raw_cast_ms']==before['raw_cast_ms'] and after['damage']>=before['damage']
    receipt=dict(status='PASS',complete=True,count=4,expected_count=4,cases=cases,native_damage_landed=True,matrix_receipt_sha256=run.sha(R/'matrix-result.json'),controlled_build_receipt_sha256=run.sha(R/'build-result.json'),diagnostic_zone_sha256=run.sha(R/'zone'),baseline_zone=json.loads((R/'build-result.json').read_bytes())['baseline_zone'],rows=rows,scope='Actual purchased-AA cast and native Damage/resource path; passive captured NPC, no NPC processing or terrain. Separate from36 active raid/direct cases; no claim that an interrupted raid cast landed.')
    (R/'mana-blaze-result.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
if __name__=='__main__':main()
