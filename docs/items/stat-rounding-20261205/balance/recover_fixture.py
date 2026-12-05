"""Recover the stopped public-only tmpfs fixture; never access active game DBs."""
import gzip,hashlib,json,subprocess
from pathlib import Path
DB='nightcap_classic_balance_20261204';C='nightcap-classic-balance-db-20261204';B='nightcap-qa-build-20261127'
R='/tmp/nightcap-balance-classic-20261204'
DUMP=Path('E:/EQ_Local_Dev/artifacts/classic-balance-20261204/public-content.sql.gz')
def run(args,data=None):return subprocess.check_output(args,input=data)
def main():
    assert hashlib.sha256(DUMP.read_bytes()).hexdigest()=='d6742868a5d4f8ea5d8d1750ac6915557d50b1907b1ac997563dfcf887eb10dd'
    network=json.loads(run(['docker','inspect',B,'--format','{{json .NetworkSettings.Networks}}']))
    assert set(network)=={'nightcap-classic-balance-net-20261204'}
    names=run(['docker','exec',C,'mariadb','-uroot','-N','-B','-e','SHOW DATABASES;']).decode().splitlines()
    assert DB not in names,'Existing fixture refuses reimport'
    run(['docker','exec','-i',C,'mariadb','-uroot'],('CREATE DATABASE '+DB+';').encode())
    proc=subprocess.Popen(['docker','exec','-i',C,'mariadb','-uroot',DB],stdin=subprocess.PIPE)
    with gzip.open(DUMP,'rb') as source:
        while block:=source.read(1024*1024):proc.stdin.write(block)
    proc.stdin.close();assert proc.wait()==0
    # Keep the existing private runtime configuration inside the isolated builder.
    code="""import json,subprocess
from pathlib import Path
c=json.loads(Path('/tmp/nightcap-balance-classic-20261204/eqemu_config.json').read_text())['server']['database']
assert c['db']=='nightcap_classic_balance_20261204' and c['host']=='nightcap-classic-balance-db-20261204'
assert c['username']=='classic_balance_261204' and all(x in '0123456789abcdef' for x in c['password'])
q=\"CREATE USER '\"+c['username']+\"'@'%' IDENTIFIED BY '\"+c['password']+\"';GRANT ALL ON nightcap_classic_balance_20261204.* TO '\"+c['username']+\"'@'%';\"
p=subprocess.run(['mariadb','-h',c['host'],'-uroot'],input=q,text=True,capture_output=True)
assert p.returncode==0,'Private fixture account recovery failed'
"""
    run(['docker','exec','--user','root','-i',B,'python3','-c',code])
    counts=run(['docker','exec',C,'mariadb','-uroot','-N','-B',DB,'-e','SELECT COUNT(*) FROM account;SELECT COUNT(*) FROM character_data;SELECT COUNT(*) FROM spawn2;']).decode().splitlines()
    assert counts==['0','0','0'],counts
    print('Recovered isolated public fixture; account/profile/spawn rows remain zero')
if __name__=='__main__':main()
