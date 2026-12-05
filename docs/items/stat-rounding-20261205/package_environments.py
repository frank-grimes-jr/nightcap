"""Build exact environment-specific packages offline; does not deploy."""
import subprocess,sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];art=ROOT/'artifacts/stat-rounding-20261205';source=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
for env,version in [('local','v2'),('production','v1')]:
 local=env=='local';archive='E:/EQ_Local_Dev/artifacts/stat-rounding-20261205/runtime-local-v1' if local else '/mnt/archive/item-stat-rounding-20261205/runtime-v1'
 if local:Path(archive).mkdir(parents=True,exist_ok=True)
 args=[sys.executable,str(HERE/'ops/package.py'),'package','--destination',str(art/('release-'+env+'-v1')),'--capture',str(art/(env+'-baseline-'+version+'.json')),'--preimages',str(art/(env+'-preimages-'+version+'.json.gz')),'--forward',str(art/(env+'-forward.sql.gz')),'--rollback',str(art/(env+'-rollback.sql.gz')),'--layout',str(HERE/'balance'/('item-layout-local.json' if local else 'item-layout.json')),'--provenance',str(HERE/'balance'/('item-layout-receipt-local.json' if local else 'item-layout-receipt.json')),'--contract',str(ROOT/'docs/balance/classic-20261204/native'/env/'runtime-contract.json'),'--contract-proof',str(ROOT/('docs/balance/classic-20261204/native/local/build.json' if local else 'docs/releases/item-attunement-all-20261204/build.json')),'--source',source,'--archive',archive]
 subprocess.run(args,cwd=ROOT,check=True)
