"""Build only the fresh AA-baseline v6 package from exact reviewed inputs."""
import argparse,json,sys
from pathlib import Path
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE));from package_production_aa import package
import aa_baseline

def main():
 p=argparse.ArgumentParser();p.add_argument('--packaging-source',required=True);a=p.parse_args()
 art=ROOT/'artifacts/stat-rounding-20261205';native=Path('E:/EQ_Local_Dev/artifacts/stat-rounding-20261205/balance/native/production-aa');inputs=HERE/'balance/native';layout=inputs/'production-aa'
 args=SimpleNamespace(destination=art/'release-production-v6',capture=art/'production-baseline-v3.json',preimages=art/'production-preimages-v3.json.gz',
  forward=art/'paired-production-forward.sql.gz',rollback=art/'paired-production-rollback.sql.gz',layout=layout/'item-layout.json',layout_proof=layout/'item-layout-receipt.json',
  before_contract=inputs/'before-runtime-contract.json',after_contract=ROOT/'docs/dungeons/runtime-contract.json',lantern_before=inputs/'lantern-before.json',lantern_after=inputs/'lantern-after.json',
  zone=native/'zone',validator=native/'cache_validator',build=native/'build.json',aa_catalog=art/'production-aa-catalog-v3.json',packaging_source=a.packaging_source,
  archive='/mnt/archive/item-stat-rounding-20261205/runtime-v6',image_ref=aa_baseline.IMAGE)
 result=package(args)
 with (HERE/'paired-package-production-v6.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps(result))
if __name__=='__main__':main()
