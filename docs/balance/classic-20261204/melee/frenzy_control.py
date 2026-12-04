"""Synthetic same-stat branch control; primary Human Berserker is NOT a legal creation."""
import copy
import json
from pathlib import Path
import subprocess
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
BUILDER='nightcap-qa-build-20261127';DB='nightcap_classic_balance_20261204';CONTAINER='nightcap-classic-balance-db-20261204';R='/tmp/nightcap-balance-classic-20261204'
def main():
    data=json.loads((HERE/'input.json').read_bytes());base=json.loads((HERE/'profiles.json').read_bytes())
    war=next(r for r in base if r['id']=='pre_raid-war_berserker-twohand')
    cases=[]
    for ident,classes in [(927003,[1,16]),(927004,[16,1])]:
        c=copy.deepcopy(war);c.update(id='synthetic-frenzy-primary-'+str(classes[0]),classes=classes,character_id=ident,
            aa_rank_ids=[],aa_budget=0,skills=[74],weapons=False,bow=False,behind=False,seed=42,duration_ms=120000,npc_id=32002,
            scope='SYNTHETIC SAME-STAT BRANCH CONTROL, NOT LEGAL PRIMARY HUMAN BERSERKER CREATION')
        cases.append(c)
    data['melee_cases']=cases;data['policy']={};data['cases']=[]
    target=HERE/'frenzy-input.json';target.write_text(json.dumps(data,indent=2)+'\n')
    query='INSERT INTO character_multiclass(character_id,class2,class3) VALUES (927003,16,0),(927004,1,0) ON DUPLICATE KEY UPDATE class2=VALUES(class2),class3=VALUES(class3);'
    subprocess.run(['docker','exec','-i',CONTAINER,'mariadb','-uroot',DB],input=query,text=True,check=True)
    subprocess.run(['docker','cp',str(target),BUILDER+':'+R+'/frenzy-input.json'],check=True)
    subprocess.run(['docker','exec','--user','root','-w',R,BUILDER,R+'/diagnostic-melee/zone','tests:balance',R+'/frenzy-input.json',R+'/frenzy-output.json'],check=True)
    subprocess.run(['docker','cp',BUILDER+':'+R+'/frenzy-output.json',str(HERE/'frenzy-output.json')],check=True)
    rows=json.loads((HERE/'frenzy-output.json').read_bytes())['melee_cases']
    print(json.dumps([dict(id=r['id'],stage=r['stage'],requests=r['skill_requests'],damage=r['damage']) for r in rows]))
if __name__=='__main__':main()
