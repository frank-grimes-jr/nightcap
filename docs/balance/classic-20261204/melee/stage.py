"""Install only this cohort's synthetic membership into the private fixture."""
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
DB='nightcap_classic_balance_20261204'
CONTAINER='nightcap-classic-balance-db-20261204'
BUILDER='nightcap-qa-build-20261127'
R='/tmp/nightcap-balance-classic-20261204'

def sql(query):
    return subprocess.check_output(['docker','exec','-i',CONTAINER,'mariadb','-uroot','-N','-B',DB],input=query,text=True)

def main():
    profiles=json.loads((HERE/'profiles.json').read_bytes())
    assert {p['character_id'] for p in profiles}==set(range(925001,925036))
    assert all('base_stats' in p and 'deity' in p for p in profiles)
    assert sql('SELECT COUNT(*) FROM account;SELECT COUNT(*) FROM character_data;').splitlines()==['0','0']
    ids=set(map(int,sql('SELECT character_id FROM character_multiclass;').splitlines()))
    assert ids<=set(range(924001,924036))|set(range(925001,925036))|set(range(926001,926005))|set(range(927001,927005))
    values=[]
    for p in profiles:
        classes=p['classes'];assert len(classes)==2 and all(1<=c<=16 for c in classes)
        values.append(f"({p['character_id']},{classes[1]},0)")
    sql('INSERT INTO character_multiclass(character_id,class2,class3) VALUES '+','.join(values)+
        ' ON DUPLICATE KEY UPDATE class2=VALUES(class2),class3=VALUES(class3);')
    assert sql('SELECT COUNT(*) FROM account;SELECT COUNT(*) FROM character_data;').splitlines()==['0','0']
    subprocess.run(['docker','cp',str(HERE/'input.json'),BUILDER+':'+R+'/melee-input.json'],check=True)
    print('Staged 35 synthetic memberships and melee-input.json; zero player/account rows')

if __name__=='__main__':main()

