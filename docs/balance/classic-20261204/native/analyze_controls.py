"""Check sympathetic, proc and cap controls across unchanged/candidate code."""
import argparse
import json
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--artifacts',type=Path,required=True);p.add_argument('--tag',default='v2');a=p.parse_args()
    def read(arm):return json.loads((a.artifacts/('controls-'+a.tag+'-'+arm+'-results.json')).read_bytes())
    before,after=read('baseline'),read('candidate')
    b={(r['id'],r['stage']):r for r in before['healing_controls']};c={(r['id'],r['stage']):r for r in after['healing_controls']}
    assert b.keys()==c.keys()
    report=[];unchanged=0;proc_count=0
    for key,x in b.items():
        y=c[key]
        assert x['attributes']==y['attributes'] and x['aa']==y['aa']
        assert x['paladin_procs']==y['paladin_procs'];proc_count+=len(x['paladin_procs'])
        assert x['synthetic_cap_control']==y['synthetic_cap_control']
        caps=x['synthetic_cap_control']
        if key[0]=='hunt-healing_headroom':assert caps['heal_headroom']==30 and caps['spell_headroom']==0
        if key[0]=='hunt-spell_headroom':assert caps['spell_headroom']==30 and caps['heal_headroom']==0
        for original,candidate in zip(x['spells'],y['spells'],strict=True):
            assert original['spell']==candidate['spell']
            if original['spell']!=17:assert original==candidate;unchanged+=1
            else:assert candidate['direct']>=original['direct']
            for row in (original,candidate):
                assert row['sympathetic']==min(48,row['direct']//20)
                assert row['overheal']==min(2,row['sympathetic'])
                assert row['casts_off_on'][1]-row['casts_off_on'][0]==row['sympathetic']
        report.append({'id':key[0],'gear':key[1],'caps':x['synthetic_cap_control'],
            'heal_amount':x['attributes']['heal_amount'],'spell_damage':x['attributes']['spell_damage']})
    result={'passed':True,'same_gear_cells':len(b),'unchanged_nonLight_spells':unchanged,'unchanged_Paladin_proc_cells':proc_count,
        'controls':'native completed-cast sympathetic once-only5% capped48, duplicate slot receipt maximum, overheal2, worn precedence, six proc ranks, native750+Hunt headroom cap',
        'gear_cells':report,'limits':'Synthetic5000stat chest clones test engine caps only; not obtainable gear. This is formula/delivery validation, not encounters.'}
    (a.artifacts/('controls-'+a.tag+'-analysis.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
