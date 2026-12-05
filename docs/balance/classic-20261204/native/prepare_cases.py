"""Stage parent-reviewed progression cases into the isolated fixture only."""
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent
DB='nightcap_classic_balance_20261204'
CONTAINER='nightcap-classic-balance-db-20261204'
BUILDER='nightcap-qa-build-20261127'
R='/tmp/nightcap-balance-classic-20261204'


def main():
    profiles=json.loads((PARENT/'profiles.json').read_bytes())
    inputs=json.loads((PARENT/'baseline-input.json').read_bytes())
    policy=json.loads((PARENT/'item-policy.json').read_bytes())['policy']
    assert set(int(p['character_id']) for p in profiles)==set(range(924001,924036))
    expected={}
    for p in profiles:
        classes=p['classes'];assert 1<=len(classes)<=3
        expected[p['character_id']]=(classes[1:] + [0,0])[:2]
    check=subprocess.check_output(['docker','exec',CONTAINER,'mariadb','-uroot','-N','-B',DB,'-e',
        'SELECT COUNT(*) FROM account;SELECT COUNT(*) FROM character_data;SELECT COUNT(*) FROM character_multiclass;'],text=True).splitlines()
    assert check[:2]==['0','0'],'Refuse player fixture'
    if check[2]!='0':
        ids=subprocess.check_output(['docker','exec',CONTAINER,'mariadb','-uroot','-N','-B',DB,'-e',
            'SELECT character_id FROM character_multiclass ORDER BY character_id;'],text=True).splitlines()
        allowed=set(range(924001,924036))|set(range(925001,925036))|set(range(926001,926005))|set(range(927001,927005))
        actual=list(map(int,ids))
        assert len(actual)==int(check[2]) and set(actual)<=allowed,'Refuse unrelated multiclass rows'
    rows=','.join('('+','.join(map(str,[ident,*classes]))+')' for ident,classes in expected.items())
    query='INSERT INTO character_multiclass(character_id,class2,class3) VALUES '+rows+' ON DUPLICATE KEY UPDATE class2=VALUES(class2),class3=VALUES(class3);'
    subprocess.run(['docker','exec','-i',CONTAINER,'mariadb','-uroot',DB],input=query,text=True,check=True)
    inputs['policy']={k:{'stats':v} for k,v in policy.items()}
    by_character={p['character_id']:p for p in profiles}
    smoke=dict(inputs);smoke['cases']=[];smoke['offense_cases']=[]
    stages=sorted({p['stage'] for p in profiles})
    for stage in stages:
        selected=[c for c in inputs['cases'] if by_character[c['character_id']]['stage']==stage and c['heal_spell']==17 and not c['aa_rank_ids']]
        if selected:smoke['cases'].append(selected[0])
        selected=[c for c in inputs['offense_cases'] if by_character[c['character_id']]['stage']==stage and not c['aa_rank_ids']]
        if selected:smoke['offense_cases'].append(selected[0])
    for name,data in [('input.json',inputs),('smoke-input.json',smoke)]:
        target=HERE/name;target.write_text(json.dumps(data,indent=2)+'\n')
        subprocess.run(['docker','cp',str(target),BUILDER+':'+R+'/'+name],check=True)
    augment=json.loads((PARENT/'augment-input.json').read_bytes());augment['policy']=inputs['policy']
    controls=dict(augment);controls['cases']=[];controls['offense_cases']=[]
    controls['healing_controls']=[c for c in augment['cases'] if c['classes'][0]==3 and c['seed']==1 and not c['aa_rank_ids'] and c['attackers']==1 and c['heal_spell']==17]
    assert len(controls['healing_controls'])==3
    for name,data in [('augment-input.json',augment),('controls-input.json',controls)]:
        target=HERE/name;target.write_text(json.dumps(data,indent=2)+'\n')
        subprocess.run(['docker','cp',str(target),BUILDER+':'+R+'/'+name],check=True)
    print(json.dumps({'profiles':len(profiles),'stages':stages,'pressure':len(inputs['cases']),
                      'offense':len(inputs['offense_cases']),'smoke_pressure':len(smoke['cases']),'smoke_offense':len(smoke['offense_cases'])}))


if __name__=='__main__':main()
