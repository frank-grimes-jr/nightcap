"""Verify same-gear code controls and report matched native pressure outcomes."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def load(p):return json.loads(p.read_bytes())


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--artifacts',type=Path,required=True)
    p.add_argument('--input',type=Path,required=True)
    p.add_argument('--mode',default='full')
    a=p.parse_args();root=a.artifacts
    b=load(root/(a.mode+'-baseline-results.json'));c=load(root/(a.mode+'-candidate-results.json'))
    inputs=load(a.input);source={r['id']:r for r in inputs['cases']}
    assert b['effective_rules']==c['effective_rules']
    arms={}
    for label,data in [('baseline',b),('candidate',c)]:
        rows={(r['id'],r['stage']):r for r in data['cases']}
        assert len(rows)==2*len(source)==len(data['cases'])
        assert set(rows)=={(i,s) for i in source for s in ('before','after')}
        for r in rows.values():
            assert r['damage']>0 and r['attempts']>0
            assert r['metrics']['hp']+r['healing']+r['hp_regen']-r['damage']==r['hp_end'],(r['id'],'health accounting')
            assert r['starts']==r['landed_casts']+r['failed_started_casts']+int(r['pending_cast']),(r['id'],'cast accounting')
            if r['id'].startswith('aug-dodging-'):
                assert r['metrics']['defensive']['dodge']==10,(r['id'],'Dodging scale/worn effect stacked')
        arms[label]=rows
    preserved=Counter();changed_light=[];gear_effects=[]
    for key,before in arms['baseline'].items():
        after=arms['candidate'][key];spell=source[key[0]]['heal_spell']
        if spell!=17:
            assert before==after,('Unchanged-spell code control differs',key,spell)
            preserved[spell]+=1
        else:
            assert after['metrics']['healing_sample']>=before['metrics']['healing_sample'],('Light direct heal reduced',key)
            changed_light.append({'id':key[0],'gear':key[1],'healing_sample':[before['metrics']['healing_sample'],after['metrics']['healing_sample']],
                'outcome':[before['result'],after['result']], 'effective_healing':[before['healing'],after['healing']],
                'elapsed_ms':[before['elapsed_ms'],after['elapsed_ms']], 'landed':[before['landed_casts'],after['landed_casts']],
                'failed_started':[before['failed_started_casts'],after['failed_started_casts']], 'mana_end':[before['mana_end'],after['mana_end']]})
    for label,rows in arms.items():
        for ident in source:
            before,after=rows[(ident,'before')],rows[(ident,'after')]
            for field in ('hp','mana','heal_amount','spell_damage'):
                assert after['metrics'][field]>=before['metrics'][field],(label,ident,'item stat reduction',field)
            assert after['metrics']['healing_sample']>=before['metrics']['healing_sample'],(label,ident,'gear heal reduction')
            if before['result']!=after['result']:
                gear_effects.append({'code':label,'id':ident,'outcome':[before['result'],after['result']]})
    assert b.get('offense_cases',[])==c.get('offense_cases',[]),'Light-only code changed offensive controls'
    summary={'passed':True,'mode':a.mode,'pressure_pairs_per_code':len(source),
        'exact_same_gear_unchanged_spell_cells':dict(preserved),'offense_code_controls':len(b.get('offense_cases',[])),
        'outcomes':{label:{stage:dict(Counter(r['result'] for (ident,s),r in rows.items() if s==stage)) for stage in ('before','after')} for label,rows in arms.items()},
        'light_same_gear':changed_light,'gear_outcome_changes':gear_effects,
        'input_sha256':hashlib.sha256(a.input.read_bytes()).hexdigest(),
        'limits':'Controlled primary-hand NPC pressure with real cast completion and combat regen, not full NPC AI/bash/raid encounters. Effective healing depends on damage and fight length; increased healing amount alone is not increased survival. Owner gameplay acceptance open.'}
    (root/(a.mode+'-analysis.json')).write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('light_same_gear','gear_outcome_changes')},indent=2))


if __name__=='__main__':main()
