"""Build one new paired package from reviewed source and a fresh public capture."""
import argparse,gzip,hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE/'ops'));import paired_package
from rounded_item_migration import generate

def main():
 p=argparse.ArgumentParser();p.add_argument('environment',choices=('local','production'));p.add_argument('--source',required=True);p.add_argument('--attempt',choices=('v2','v3','v4','v5'),default='v2');a=p.parse_args()
 art=ROOT/'artifacts/stat-rounding-20261205';env=a.environment
 version={'local':'v3','production':'v2'}[env]
 capture=art/(env+'-baseline-'+version+'.json');preimages=art/(env+'-preimages-'+version+'.json.gz')
 data=json.loads(gzip.decompress(preimages.read_bytes()))
 for name in ('tools/item_stat_rounding.py','tools/rounded_item_migration.py','tools/item_stat_contracts.py','server-mods/code/common/dungeon_contract.h','server-mods/code/common/last_lantern_catalog.h','docs/dungeons/runtime-contract.json'):
  committed=subprocess.check_output(['git','show',a.source+':'+name],cwd=ROOT).decode().replace('\r\n','\n')
  assert committed==(ROOT/name).read_text(encoding='utf8'),name
 for name in ('paired_package.py','paired_runtime.py','paired_release.py','contract_pair.py','lantern_contract.py','world_start.py','public_float.py'):
  rel='docs/items/stat-rounding-20261205/ops/'+name
  assert subprocess.check_output(['git','show',a.source+':'+rel],cwd=ROOT).decode().replace('\r\n','\n')==(ROOT/rel).read_text(encoding='utf8'),rel
 sql={}
 for reverse,action in ((False,'forward'),(True,'rollback')):
  path=art/('paired-'+env+'-'+action+'.sql.gz');raw=gzip.compress(generate(data,reverse).encode(),mtime=0)
  if path.exists():assert path.read_bytes()==raw
  else:
   with path.open('xb') as f:f.write(raw)
  sql[action]=path
 native=Path('E:/EQ_Local_Dev/artifacts/stat-rounding-20261205/balance/native')/env
 proof=json.loads((native/'build.json').read_bytes());assert proof['status']=='PASS'
 for name,pin in proof['headers'].items():assert hashlib.sha256((ROOT/'server-mods/code/common'/name).read_bytes()).hexdigest()==pin
 archive='E:/EQ_Local_Dev/artifacts/stat-rounding-20261205/runtime-local-'+a.attempt if env=='local' else '/mnt/archive/item-stat-rounding-20261205/runtime-'+a.attempt
 if env=='local':Path(archive).mkdir(parents=True,exist_ok=True)
 refs=json.loads((art/'paired-image-refs.json').read_bytes());balance=HERE/'balance';inputs=balance/'native'
 result=paired_package.package(art/('release-'+env+'-'+a.attempt),capture,preimages,sql['forward'],sql['rollback'],
  balance/('item-layout-local.json' if env=='local' else 'item-layout.json'),
  balance/('item-layout-receipt-local.json' if env=='local' else 'item-layout-receipt.json'),
  inputs/'before-runtime-contract.json',ROOT/'docs/dungeons/runtime-contract.json',inputs/'lantern-before.json',inputs/'lantern-after.json',
  native/'zone',native/'cache_validator',native/'build.json',a.source,archive,refs[env])
 with (HERE/('paired-package-'+env+'-'+a.attempt+'.json')).open('x') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps(result))

if __name__=='__main__':main()
