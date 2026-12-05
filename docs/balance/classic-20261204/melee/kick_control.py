"""Confirm the held-Warrior Kick handler gate using two legal base classes."""
import copy
import json
from pathlib import Path
import subprocess
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
BUILDER='nightcap-qa-build-20261127';DB='nightcap_classic_balance_20261204';CONTAINER='nightcap-classic-balance-db-20261204';R='/tmp/nightcap-balance-classic-20261204'
def main():
    data=json.loads((HERE/'input.json').read_bytes());base=json.loads((BASE/'profiles.json').read_bytes())
    pal=next(r for r in base if r['id']=='pre_raid-palwar');war=next(r for r in base if r['id']=='pre_raid-war_monk')
    cases=[]
    for ident,classes,creation in [(927001,[3,1],pal),(927002,[1,3],war)]:
        c=copy.deepcopy(pal);c.update(id='kick-primary-'+str(classes[0]),classes=classes,character_id=ident,
            base_stats=creation['base_stats'],deity=creation['deity'],aa_rank_ids=[],aa_budget=0,skills=[30],
            weapons=True,bow=False,behind=False,seed=42,duration_ms=120000,npc_id=32002)
        cases.append(c)
    data['melee_cases']=cases;data['policy']={};data['cases']=[]
    target=HERE/'kick-input.json';target.write_text(json.dumps(data,indent=2)+'\n')
    query='INSERT INTO character_multiclass(character_id,class2,class3) VALUES (927001,1,0),(927002,3,0) ON DUPLICATE KEY UPDATE class2=VALUES(class2),class3=VALUES(class3);'
    subprocess.run(['docker','exec','-i',CONTAINER,'mariadb','-uroot',DB],input=query,text=True,check=True)
    subprocess.run(['docker','cp',str(target),BUILDER+':'+R+'/kick-input.json'],check=True)
    subprocess.run(['docker','exec','--user','root','-w',R,BUILDER,R+'/diagnostic/zone','tests:balance',R+'/kick-input.json',R+'/kick-output.json'],check=True)
    subprocess.run(['docker','cp',BUILDER+':'+R+'/kick-output.json',str(HERE/'kick-output.json')],check=True)
    rows=json.loads((HERE/'kick-output.json').read_bytes())['melee_cases']
    print(json.dumps([dict(id=r['id'],stage=r['stage'],requests=r['skill_requests'],channels={k:v for k,v in r['channels'].items() if v['action']=='skill_30'}) for r in rows]))
if __name__=='__main__':main()
