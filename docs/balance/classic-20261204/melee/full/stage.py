"""Stage exactly three synthetic arena clients in the private balance fixture."""
import json
from pathlib import Path
import subprocess
HERE=Path(__file__).resolve().parent
DB='nightcap_classic_balance_20261204'
CONTAINER='nightcap-classic-balance-db-20261204'
BUILDER='nightcap-qa-build-20261127'
R='/tmp/nightcap-balance-classic-20261204/melee-full'
def sql(q):
    return subprocess.check_output(['docker','exec','-i',CONTAINER,'mariadb','-uroot','-N','-B',DB],input=q,text=True)
def main():
    rows=json.loads((HERE/'membership.json').read_bytes());assert {r['character_id'] for r in rows}=={926001,926002,926003,926004}
    assert sql('SELECT COUNT(*) FROM account;SELECT COUNT(*) FROM character_data;').splitlines()==['0','0']
    values=[]
    for row in rows:
        classes=row['classes'];assert 2<=len(classes)<=3 and all(1<=c<=16 for c in classes)
        second,third=(classes[1:]+[0])[:2];values.append(f"({row['character_id']},{second},{third})")
    sql('INSERT INTO character_multiclass(character_id,class2,class3) VALUES '+','.join(values)+' ON DUPLICATE KEY UPDATE class2=VALUES(class2),class3=VALUES(class3);')
    for name in ('cases.json.gz','run.py'):
        subprocess.run(['docker','cp',str(HERE/name),BUILDER+':'+R+'/'+name],check=True)
    print('Staged 4 synthetic full-encounter clients and public cases; no player/account rows')
if __name__=='__main__':main()
